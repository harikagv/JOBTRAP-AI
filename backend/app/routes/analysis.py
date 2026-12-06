"""Analysis endpoints for jobs, internships, recruitment emails, URLs, and company verification."""

from __future__ import annotations

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.database import get_db, utc_now_iso
from app.ml.predictor import get_risk_engine
from app.ml.preprocessor import strip_html_safely
from app.schemas.schemas import (
    CompanyVerifyRequest,
    EmailAnalysisRequest,
    ExplainableReport,
    InternshipAnalysisRequest,
    JobAnalysisRequest,
    URLAnalysisRequest,
)
from app.utils.sample_data import get_samples_by_module
from app.utils.security import get_current_user


router = APIRouter(prefix="/api", tags=["Analysis"])

ALLOWED_EMAIL_EXTENSIONS = {".txt", ".eml", ".md", ".html", ".htm"}
MAX_UPLOAD_BYTES = 1_048_576  # 1 MB


def _persist_analysis(
    user_id: str,
    collection_name: str,
    report: ExplainableReport,
    raw_input: Dict[str, Any],
) -> None:
    db = get_db()
    report_dict = report.model_dump()
    created_at = report.analysis_timestamp or utc_now_iso()

    analysis_record = {
        "analysis_id": report.analysis_id,
        "user_id": user_id,
        "analysis_type": report.analysis_type,
        "title": report.title,
        "company_name": report.company_name,
        "overall_risk_score": report.overall_risk_score,
        "risk_category": report.risk_category,
        "ml_prediction": report.ml_assessment.prediction,
        "indicator_titles": [ind.title for ind in report.suspicious_indicators],
        "input_data": raw_input,
        "created_at": created_at,
    }
    db.get_collection(collection_name).insert_one(analysis_record)

    report_record = {
        **report_dict,
        "user_id": user_id,
        "source_collection": collection_name,
        "created_at": created_at,
    }
    db.get_collection("Reports").insert_one(report_record)


@router.get("/samples")
def list_sample_test_cases(module: Optional[str] = None) -> Dict[str, Any]:
    return {"samples": get_samples_by_module(module)}


@router.post("/analyze/job", response_model=ExplainableReport)
def analyze_job(
    payload: JobAnalysisRequest,
    current_user: dict = Depends(get_current_user),
) -> ExplainableReport:
    engine = get_risk_engine()
    report = engine.analyze_job_or_internship(payload.model_dump(), module="job")
    _persist_analysis(current_user["user_id"], "JobAnalyses", report, payload.model_dump())
    return report


@router.post("/analyze/internship", response_model=ExplainableReport)
def analyze_internship(
    payload: InternshipAnalysisRequest,
    current_user: dict = Depends(get_current_user),
) -> ExplainableReport:
    engine = get_risk_engine()
    report = engine.analyze_job_or_internship(payload.model_dump(), module="internship")
    _persist_analysis(current_user["user_id"], "JobAnalyses", report, payload.model_dump())
    return report


@router.post("/analyze/email", response_model=ExplainableReport)
def analyze_email(
    payload: EmailAnalysisRequest,
    current_user: dict = Depends(get_current_user),
) -> ExplainableReport:
    engine = get_risk_engine()
    report = engine.analyze_email(payload.model_dump())
    _persist_analysis(current_user["user_id"], "EmailAnalyses", report, payload.model_dump())
    return report


@router.post("/analyze/email/upload", response_model=ExplainableReport)
async def analyze_email_file(
    file: UploadFile = File(...),
    subject: str = Form(default=""),
    sender_email: str = Form(default=""),
    sender_name: str = Form(default=""),
    company_name: str = Form(default=""),
    current_user: dict = Depends(get_current_user),
) -> ExplainableReport:
    filename = (file.filename or "").lower()
    if not any(filename.endswith(ext) for ext in ALLOWED_EMAIL_EXTENSIONS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed extensions: {', '.join(sorted(ALLOWED_EMAIL_EXTENSIONS))}",
        )

    raw_bytes = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Uploaded email file exceeds the 1 MB safety limit.",
        )

    try:
        decoded = raw_bytes.decode("utf-8", errors="replace")
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to decode uploaded text file.",
        ) from exc

    cleaned_body = strip_html_safely(decoded)
    if len(cleaned_body) < 20:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Extracted email content must be at least 20 characters.",
        )

    payload_dict = {
        "subject": subject or f"Uploaded File: {file.filename}",
        "sender_email": sender_email,
        "sender_name": sender_name,
        "company_name": company_name,
        "email_body": cleaned_body[:30000],
    }
    engine = get_risk_engine()
    report = engine.analyze_email(payload_dict)
    _persist_analysis(current_user["user_id"], "EmailAnalyses", report, payload_dict)
    return report


@router.post("/analyze/url", response_model=ExplainableReport)
def analyze_url(
    payload: URLAnalysisRequest,
    current_user: dict = Depends(get_current_user),
) -> ExplainableReport:
    engine = get_risk_engine()
    report = engine.analyze_url(payload.model_dump())
    _persist_analysis(current_user["user_id"], "URLAnalyses", report, payload.model_dump())
    return report


@router.post("/company/verify", response_model=ExplainableReport)
def verify_company(
    payload: CompanyVerifyRequest,
    current_user: dict = Depends(get_current_user),
) -> ExplainableReport:
    engine = get_risk_engine()
    report = engine.verify_company(payload.model_dump())
    _persist_analysis(current_user["user_id"], "JobAnalyses", report, payload.model_dump())
    return report
