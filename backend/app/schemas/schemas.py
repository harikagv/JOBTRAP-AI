"""Pydantic schemas for requests and responses across JOBTRAP AI."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


RiskCategory = Literal["LOW RISK", "MEDIUM RISK", "HIGH RISK", "VERY HIGH RISK"]
AnalysisType = Literal["job", "internship", "email", "url", "company"]


# ---------- Authentication ----------

class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="student", max_length=50)
    institution: str = Field(default="", max_length=120)

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return cleaned


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserProfile(BaseModel):
    user_id: str
    full_name: str
    email: EmailStr
    role: str
    institution: str = ""
    created_at: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfile


# ---------- Analysis Requests ----------

class JobAnalysisRequest(BaseModel):
    job_title: str = Field(..., min_length=2, max_length=200)
    company_name: str = Field(default="", max_length=200)
    recruiter_info: str = Field(default="", max_length=300)
    salary_details: str = Field(default="", max_length=200)
    job_location: str = Field(default="", max_length=200)
    eligibility_requirements: str = Field(default="", max_length=1000)
    application_url: str = Field(default="", max_length=1000)
    description: str = Field(..., min_length=20, max_length=20000)


class InternshipAnalysisRequest(JobAnalysisRequest):
    """Uses the same rich structure tailored to internship advertisements."""
    pass


class EmailAnalysisRequest(BaseModel):
    subject: str = Field(default="", max_length=300)
    sender_email: str = Field(default="", max_length=254)
    sender_name: str = Field(default="", max_length=150)
    company_name: str = Field(default="", max_length=200)
    email_body: str = Field(..., min_length=20, max_length=30000)


class URLAnalysisRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=2000)
    context_note: str = Field(default="", max_length=500)


class CompanyVerifyRequest(BaseModel):
    company_name: str = Field(..., min_length=2, max_length=200)
    company_website: str = Field(default="", max_length=1000)
    recruiter_name: str = Field(default="", max_length=150)
    recruiter_email: str = Field(default="", max_length=254)


# ---------- Explainable Output Structures ----------

class DetectedIndicator(BaseModel):
    code: str
    title: str
    category: str
    matched_text: str = ""
    explanation: str
    risk_contribution: Literal["Low", "Medium", "High", "Critical"]
    score_impact: int = Field(..., ge=0, le=100)


class PositiveIndicator(BaseModel):
    title: str
    explanation: str


class URLCheckResult(BaseModel):
    url_provided: bool
    is_valid_safe_url: bool
    normalized_url: Optional[str] = None
    validation_error: Optional[str] = None
    domain: Optional[str] = None
    scheme: Optional[str] = None
    uses_https: bool = False
    is_ip_address: bool = False
    is_shortener: bool = False
    subdomain_count: int = 0
    suspicious_keywords_found: List[str] = Field(default_factory=list)
    lookalike_targets: List[str] = Field(default_factory=list)
    url_risk_score: int = 0
    checks_summary: List[Dict[str, Any]] = Field(default_factory=list)
    disclaimer: str = (
        "Static URL checks identify structural and lexical risk indicators only; "
        "they do not prove a website is fraudulent or legitimate."
    )


class CompanyAssessmentResult(BaseModel):
    company_name: str = ""
    company_website: str = ""
    website_domain: Optional[str] = None
    recruiter_name: str = ""
    recruiter_email: str = ""
    recruiter_email_domain: Optional[str] = None
    uses_free_email_provider: bool = False
    domain_matches_email: Optional[bool] = None
    verification_status: Literal[
        "Insufficient Information",
        "Mismatch / Warning Signals Detected",
        "Consistent Basic Signals (Unverified Externally)",
    ] = "Insufficient Information"
    available_evidence: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    verification_limitations: List[str] = Field(default_factory=list)
    company_risk_score: int = 0


class MLModelAssessment(BaseModel):
    prediction: Literal["Likely Fraudulent", "Suspicious / Review Needed", "Likely Legitimate", "Rule-Based Fallback"]
    fraud_probability: Optional[float] = None
    confidence_note: str
    model_source: str
    models_used: List[str] = Field(default_factory=list)
    rf_fraud_probability: Optional[float] = None
    xgb_fraud_probability: Optional[float] = None
    semantic_similarity_score: Optional[float] = None
    is_demo_model: bool = True


class ExplainableReport(BaseModel):
    analysis_id: str
    analysis_type: AnalysisType
    title: str
    company_name: str
    overall_risk_score: int = Field(..., ge=0, le=100)
    risk_category: RiskCategory
    ml_assessment: MLModelAssessment
    suspicious_indicators: List[DetectedIndicator] = Field(default_factory=list)
    positive_indicators: List[PositiveIndicator] = Field(default_factory=list)
    url_analysis: Optional[URLCheckResult] = None
    company_assessment: Optional[CompanyAssessmentResult] = None
    safety_recommendations: List[str] = Field(default_factory=list)
    highlighted_phrases: List[Dict[str, str]] = Field(default_factory=list)
    analysis_timestamp: str
    input_summary: Dict[str, Any] = Field(default_factory=dict)
