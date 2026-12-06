"""End-to-end FastAPI endpoint tests covering auth, analysis, history, stats, and PDF generation."""

import sys
import uuid
from pathlib import Path
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402
from app.utils.sample_data import SAMPLE_TEST_CASES  # noqa: E402


def test_full_api_workflow():
    samples = {s["id"]: s["data"] for s in SAMPLE_TEST_CASES}
    unique_email = f"test_{uuid.uuid4().hex[:8]}@student.edu"

    with TestClient(app) as client:
        # 1. Health check
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"

        # 2. Protected route rejects unauthenticated access
        unauth = client.get("/api/dashboard/stats")
        assert unauth.status_code == 401

        # 3. Register & Login
        reg = client.post(
            "/api/auth/register",
            json={
                "full_name": "Test Student",
                "email": unique_email,
                "password": "StrongPassword123!",
                "role": "student",
                "institution": "Test Institute of Technology",
            },
        )
        assert reg.status_code == 201, reg.text
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        login = client.post(
            "/api/auth/login",
            json={"email": unique_email, "password": "StrongPassword123!"},
        )
        assert login.status_code == 200
        assert login.json()["user"]["email"] == unique_email

        # 4. Empty dashboard stats for brand-new user
        empty_stats = client.get("/api/dashboard/stats", headers=headers)
        assert empty_stats.status_code == 200
        assert empty_stats.json()["kpis"]["total_analyzed"] == 0

        # 5. Analyze suspicious job, normal job, internship, email, url, company
        job_res = client.post("/api/analyze/job", json=samples["suspicious_job"], headers=headers)
        assert job_res.status_code == 200
        job_data = job_res.json()
        assert job_data["overall_risk_score"] >= 60
        job_id = job_data["analysis_id"]

        intern_res = client.post("/api/analyze/internship", json=samples["normal_internship"], headers=headers)
        assert intern_res.status_code == 200
        assert intern_res.json()["overall_risk_score"] < 30

        email_res = client.post("/api/analyze/email", json=samples["suspicious_email"], headers=headers)
        assert email_res.status_code == 200
        assert email_res.json()["overall_risk_score"] >= 60

        url_res = client.post("/api/analyze/url", json=samples["suspicious_url"], headers=headers)
        assert url_res.status_code == 200
        assert url_res.json()["overall_risk_score"] >= 50

        comp_res = client.post(
            "/api/company/verify",
            json={
                "company_name": "Northstar Cloud Systems Inc.",
                "company_website": "https://northstarcloud.com",
                "recruiter_name": "Priya Nair",
                "recruiter_email": "priya.nair@northstarcloud.com",
            },
            headers=headers,
        )
        assert comp_res.status_code == 200
        assert comp_res.json()["company_assessment"]["domain_matches_email"] is True

        # 6. Dashboard stats reflect saved records
        stats = client.get("/api/dashboard/stats", headers=headers)
        assert stats.status_code == 200
        assert stats.json()["kpis"]["total_analyzed"] == 5

        # 7. History & Report JSON & PDF export
        hist = client.get("/api/history", headers=headers)
        assert hist.status_code == 200
        assert hist.json()["total"] == 5

        rep_json = client.get(f"/api/reports/{job_id}", headers=headers)
        assert rep_json.status_code == 200
        assert rep_json.json()["analysis_id"] == job_id

        rep_pdf = client.get(f"/api/reports/{job_id}/pdf", headers=headers)
        assert rep_pdf.status_code == 200
        assert rep_pdf.headers["content-type"] == "application/pdf"
        assert rep_pdf.content.startswith(b"%PDF")

        # 8. Delete history item
        del_res = client.delete(f"/api/history/{job_id}", headers=headers)
        assert del_res.status_code == 200
        assert del_res.json()["deleted"] is True

        hist_after = client.get("/api/history", headers=headers)
        assert hist_after.json()["total"] == 4
