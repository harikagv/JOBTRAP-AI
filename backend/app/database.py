"""Database layer supporting MongoDB (PyMongo) with a persistent local JSON fallback."""

from __future__ import annotations

import json
import threading
import uuid
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from pymongo import DESCENDING, MongoClient
from pymongo.errors import PyMongoError

from app.config import get_settings


COLLECTION_NAMES = [
    "Users",
    "JobAnalyses",
    "EmailAnalyses",
    "URLAnalyses",
    "Reports",
]


class LocalCollection:
    """Thread-safe JSON-backed collection mimicking the subset of PyMongo used by JOBTRAP AI."""

    def __init__(self, name: str, storage_dir: Path) -> None:
        self.name = name
        self.file_path = storage_dir / f"{name}.json"
        self._lock = threading.RLock()
        storage_dir.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self._write_all([])

    def _read_all(self) -> List[Dict[str, Any]]:
        with self._lock:
            if not self.file_path.exists():
                return []
            try:
                raw = self.file_path.read_text(encoding="utf-8")
                data = json.loads(raw) if raw.strip() else []
                return data if isinstance(data, list) else []
            except (json.JSONDecodeError, OSError):
                return []

    def _write_all(self, docs: List[Dict[str, Any]]) -> None:
        with self._lock:
            self.file_path.write_text(
                json.dumps(docs, indent=2, default=str),
                encoding="utf-8",
            )

    @staticmethod
    def _matches(doc: Dict[str, Any], query: Dict[str, Any]) -> bool:
        for key, expected in query.items():
            if isinstance(expected, dict):
                val = doc.get(key)
                if "$in" in expected and val not in expected["$in"]:
                    return False
            else:
                if doc.get(key) != expected:
                    return False
        return True

    def insert_one(self, document: Dict[str, Any]) -> str:
        with self._lock:
            docs = self._read_all()
            doc_copy = deepcopy(document)
            doc_id = str(doc_copy.get("_id") or uuid.uuid4())
            doc_copy["_id"] = doc_id
            docs.append(doc_copy)
            self._write_all(docs)
            return doc_id

    def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self._lock:
            for doc in self._read_all():
                if self._matches(doc, query):
                    return deepcopy(doc)
            return None

    def find(
        self,
        query: Optional[Dict[str, Any]] = None,
        sort_field: str = "created_at",
        descending: bool = True,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        query = query or {}
        with self._lock:
            matched = [deepcopy(d) for d in self._read_all() if self._matches(d, query)]
            matched.sort(key=lambda d: str(d.get(sort_field, "")), reverse=descending)
            return matched[:limit]

    def delete_one(self, query: Dict[str, Any]) -> int:
        with self._lock:
            docs = self._read_all()
            new_docs = []
            deleted = 0
            for doc in docs:
                if deleted == 0 and self._matches(doc, query):
                    deleted += 1
                    continue
                new_docs.append(doc)
            if deleted:
                self._write_all(new_docs)
            return deleted

    def delete_many(self, query: Dict[str, Any]) -> int:
        with self._lock:
            docs = self._read_all()
            new_docs = [d for d in docs if not self._matches(d, query)]
            deleted = len(docs) - len(new_docs)
            if deleted:
                self._write_all(new_docs)
            return deleted

    def count_documents(self, query: Optional[Dict[str, Any]] = None) -> int:
        return len(self.find(query or {}, limit=100000))


class MongoCollectionAdapter:
    """Thin adapter around PyMongo Collection with consistent interface."""

    def __init__(self, collection) -> None:
        self._col = collection

    def insert_one(self, document: Dict[str, Any]) -> str:
        doc_copy = deepcopy(document)
        if "_id" not in doc_copy:
            doc_copy["_id"] = str(uuid.uuid4())
        res = self._col.insert_one(doc_copy)
        return str(res.inserted_id)

    def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        doc = self._col.find_one(query)
        if doc and "_id" in doc:
            doc["_id"] = str(doc["_id"])
        return doc

    def find(
        self,
        query: Optional[Dict[str, Any]] = None,
        sort_field: str = "created_at",
        descending: bool = True,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        direction = DESCENDING if descending else 1
        cursor = self._col.find(query or {}).sort(sort_field, direction).limit(limit)
        results = []
        for doc in cursor:
            if "_id" in doc:
                doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    def delete_one(self, query: Dict[str, Any]) -> int:
        res = self._col.delete_one(query)
        return int(res.deleted_count)

    def delete_many(self, query: Dict[str, Any]) -> int:
        res = self._col.delete_many(query)
        return int(res.deleted_count)

    def count_documents(self, query: Optional[Dict[str, Any]] = None) -> int:
        return int(self._col.count_documents(query or {}))


class DatabaseManager:
    """Manages MongoDB connection and falls back cleanly to local JSON storage in dev mode."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.mode: str = "uninitialized"
        self.connection_error: Optional[str] = None
        self._client: Optional[MongoClient] = None
        self._collections: Dict[str, Any] = {}
        self.connect()

    def connect(self) -> None:
        try:
            client = MongoClient(
                self.settings.mongodb_uri,
                serverSelectionTimeoutMS=2000,
                connectTimeoutMS=2000,
            )
            client.admin.command("ping")
            db = client[self.settings.mongodb_db_name]
            self._client = client
            for name in COLLECTION_NAMES:
                self._collections[name] = MongoCollectionAdapter(db[name])
            # Ensure unique email index on Users
            db["Users"].create_index("email", unique=True)
            self.mode = "mongodb"
            self.connection_error = None
        except PyMongoError as exc:
            if not self.settings.allow_local_fallback:
                raise RuntimeError(f"MongoDB connection failed and fallback disabled: {exc}") from exc
            self._client = None
            self.mode = "local_fallback"
            self.connection_error = str(exc)
            for name in COLLECTION_NAMES:
                self._collections[name] = LocalCollection(name, self.settings.local_db_dir)

    def get_collection(self, name: str):
        if name not in self._collections:
            raise KeyError(f"Unknown collection: {name}")
        return self._collections[name]

    def status(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "database_name": self.settings.mongodb_db_name if self.mode == "mongodb" else "local_json_store",
            "mongodb_connected": self.mode == "mongodb",
            "fallback_active": self.mode == "local_fallback",
            "note": (
                "Connected to MongoDB."
                if self.mode == "mongodb"
                else "MongoDB unavailable locally; running in documented local development fallback mode (backend/local_db)."
            ),
        }

    def close(self) -> None:
        if self._client is not None:
            self._client.close()


_db_manager: Optional[DatabaseManager] = None
_db_lock = threading.Lock()


def get_db() -> DatabaseManager:
    global _db_manager
    if _db_manager is None:
        with _db_lock:
            if _db_manager is None:
                _db_manager = DatabaseManager()
    return _db_manager


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
