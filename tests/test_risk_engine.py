"""Unit tests for the explainable risk scoring engine and company verification."""

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.ml.predictor import HybridRiskEngine, classify_risk_category  # noqa: E402
from app.utils.sample_data import SAMPLE_TEST_CASES  # noqa: E402


def test_risk_category_boundaries():
    assert classify_risk_category(0) == "LOW RISK"
    assert classify_risk_category(29) == "LOW RISK"
    assert classify_risk_category(30) == "MEDIUM RISK"
    assert classify_risk_category(59) == "MEDIUM RISK"
    assert classify_risk_category(60) == "HIGH RISK"
    assert classify_risk_category(79) == "HIGH RISK"
    assert classify_risk_category(80) == "VERY HIGH RISK"
    assert classify_risk_category(100) == "VERY HIGH RISK"


def test_suspicious_vs_normal_job_and_internship():
    engine = HybridRiskEngine()
    samples = {s["id"]: s["data"] for s in SAMPLE_TEST_CASES}

    susp_job = engine.analyze_job_or_internship(samples["suspicious_job"], module="job")
    assert susp_job.overall_risk_score >= 60
    assert susp_job.risk_category in {"HIGH RISK", "VERY HIGH RISK"}
    assert len(susp_job.suspicious_indicators) >= 3

    norm_job = engine.analyze_job_or_internship(samples["normal_job"], module="job")
    assert norm_job.overall_risk_score < 30
    assert norm_job.risk_category == "LOW RISK"
    assert len(norm_job.positive_indicators) >= 2

    susp_intern = engine.analyze_job_or_internship(samples["suspicious_internship"], module="internship")
    assert susp_intern.overall_risk_score >= 60
    assert susp_intern.risk_category in {"HIGH RISK", "VERY HIGH RISK"}

    norm_intern = engine.analyze_job_or_internship(samples["normal_internship"], module="internship")
    assert norm_intern.overall_risk_score < 30
    assert norm_intern.risk_category == "LOW RISK"


def test_suspicious_email_and_company_mismatch():
    engine = HybridRiskEngine()
    samples = {s["id"]: s["data"] for s in SAMPLE_TEST_CASES}

    email_rep = engine.analyze_email(samples["suspicious_email"])
    assert email_rep.overall_risk_score >= 60
    assert len(email_rep.highlighted_phrases) >= 1

    comp_rep = engine.verify_company(
        {
            "company_name": "Northstar Cloud",
            "company_website": "https://northstarcloud.com",
            "recruiter_name": "HR Desk",
            "recruiter_email": "hr.northstar@gmail.com",
        }
    )
    assert comp_rep.company_assessment is not None
    assert comp_rep.company_assessment.uses_free_email_provider is True
    assert comp_rep.company_assessment.domain_matches_email is False
    assert comp_rep.company_assessment.verification_status == "Mismatch / Warning Signals Detected"
