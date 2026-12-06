"""Company and recruiter domain consistency assessment (without false verification claims)."""

from __future__ import annotations

import re
from typing import List, Optional, Tuple
from urllib.parse import urlparse

from app.config import get_settings
from app.ml.url_analyzer import analyze_url_statically
from app.schemas.schemas import CompanyAssessmentResult, DetectedIndicator, PositiveIndicator
from app.utils.security import validate_safe_url


FREE_EMAIL_PROVIDERS = {
    "gmail.com", "yahoo.com", "yahoo.in", "outlook.com", "hotmail.com",
    "live.com", "aol.com", "proton.me", "protonmail.com", "icloud.com",
    "rediffmail.com", "yandex.com", "mail.com", "zoho.com", "gmx.com",
}


def _root_domain(domain: str) -> str:
    parts = [p for p in domain.lower().strip(".").split(".") if p]
    if len(parts) <= 2:
        return ".".join(parts)
    # Handle common two-part public suffixes like .co.in, .co.uk, .com.au
    if parts[-2] in {"co", "com", "org", "net", "ac", "edu", "gov"} and len(parts[-1]) == 2 and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def extract_email_domain(email_or_text: str) -> Optional[str]:
    if not email_or_text:
        return None
    m = re.search(r"[a-zA-Z0-9._%+-]+@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", email_or_text)
    return m.group(1).lower() if m else None


def assess_company_info(
    company_name: str = "",
    company_website: str = "",
    recruiter_name: str = "",
    recruiter_email: str = "",
) -> Tuple[CompanyAssessmentResult, List[DetectedIndicator], List[PositiveIndicator]]:
    """
    Evaluate submitted company and recruiter metadata for consistency and red flags.
    Explicitly reports missing fields and limitations; never claims official verification
    without reliable external evidence.
    """
    settings = get_settings()
    indicators: List[DetectedIndicator] = []
    positives: List[PositiveIndicator] = []
    available_evidence: List[str] = []
    missing_information: List[str] = []
    risk_points = 0

    clean_company = company_name.strip()
    clean_website = company_website.strip()
    clean_recruiter = recruiter_name.strip()
    clean_email = recruiter_email.strip()

    if clean_company:
        available_evidence.append(f"Submitted company name: '{clean_company}'.")
    else:
        missing_information.append("Company name was not provided.")
        risk_points += 15
        indicators.append(
            DetectedIndicator(
                code="COMPANY_MISSING_NAME",
                title="Missing Company Name",
                category="Company Verification",
                matched_text="",
                explanation="Legitimate postings almost always clearly identify the hiring organization.",
                risk_contribution="Medium",
                score_impact=15,
            )
        )

    website_domain: Optional[str] = None
    if clean_website:
        is_safe, normalized, err = validate_safe_url(clean_website)
        if is_safe and normalized:
            website_domain = (urlparse(normalized).hostname or "").lower()
            available_evidence.append(f"Parsed website domain: '{website_domain}'.")
            url_res, url_inds, _ = analyze_url_statically(normalized)
            if url_res.url_risk_score >= 30:
                risk_points += 20
                indicators.extend(url_inds)
        else:
            missing_information.append(f"Submitted company website could not be safely parsed ({err}).")
            risk_points += 20
    else:
        missing_information.append("Company website URL was not provided.")
        risk_points += 10

    if clean_recruiter:
        available_evidence.append(f"Recruiter contact provided: '{clean_recruiter}'.")
    else:
        missing_information.append("Recruiter full name or title was not provided.")

    email_domain = extract_email_domain(clean_email)
    uses_free_email = False
    domain_matches: Optional[bool] = None

    if email_domain:
        available_evidence.append(f"Recruiter email domain identified: '{email_domain}'.")
        if email_domain in FREE_EMAIL_PROVIDERS:
            uses_free_email = True
            risk_points += 26
            indicators.append(
                DetectedIndicator(
                    code="RECRUITER_FREE_WEBMAIL",
                    title="Recruiter Using Free Public Webmail Domain",
                    category="Company Verification",
                    matched_text=f"@{email_domain}",
                    explanation=(
                        f"The recruiter email uses a free webmail provider (@{email_domain}) instead of a corporate domain. "
                        "Impersonators commonly use free email accounts to pose as company HR."
                    ),
                    risk_contribution="High",
                    score_impact=26,
                )
            )
        else:
            positives.append(
                PositiveIndicator(
                    title="Non-Free Email Domain Used",
                    explanation=f"Recruiter email uses domain '{email_domain}' rather than a generic free webmail provider.",
                )
            )
    else:
        missing_information.append("Valid corporate recruiter email address was not provided.")
        risk_points += 8

    # Check domain alignment if both website and email domain exist
    if website_domain and email_domain:
        site_root = _root_domain(website_domain)
        mail_root = _root_domain(email_domain)
        if site_root == mail_root:
            domain_matches = True
            available_evidence.append(
                f"Recruiter email domain ('{mail_root}') matches company website root domain ('{site_root}')."
            )
            positives.append(
                PositiveIndicator(
                    title="Website & Recruiter Email Domain Alignment",
                    explanation=f"Both the submitted website and recruiter email belong to '{site_root}'.",
                )
            )
        else:
            domain_matches = False
            risk_points += 28
            indicators.append(
                DetectedIndicator(
                    code="COMPANY_DOMAIN_EMAIL_MISMATCH",
                    title="Company Website and Recruiter Email Domain Mismatch",
                    category="Company Verification",
                    matched_text=f"site={site_root} vs email={mail_root}",
                    explanation=(
                        f"The submitted company website ('{site_root}') does not match the recruiter's email domain ('{mail_root}'). "
                        "Verify independently whether the recruiter is an authorized third-party agency or an impersonator."
                    ),
                    risk_contribution="High",
                    score_impact=28,
                )
            )

    # Verification limitations
    limitations = [
        "JOBTRAP AI performs local structural, domain-consistency, and risk-indicator checks only.",
        "This assessment does NOT prove legal registration, corporate existence, or authorization of a recruiter.",
    ]
    if not settings.whois_api_key and not settings.clearbit_api_key:
        limitations.append(
            "Optional external registry/WHOIS API credentials are not configured; domain age, WHOIS ownership, and corporate registry records were not queried."
        )

    if indicators and any(i.risk_contribution in {"High", "Critical"} for i in indicators):
        status = "Mismatch / Warning Signals Detected"
    elif clean_company and website_domain and email_domain and domain_matches is True and not uses_free_email:
        status = "Consistent Basic Signals (Unverified Externally)"
    else:
        status = "Insufficient Information"

    return (
        CompanyAssessmentResult(
            company_name=clean_company,
            company_website=clean_website,
            website_domain=website_domain,
            recruiter_name=clean_recruiter,
            recruiter_email=clean_email,
            recruiter_email_domain=email_domain,
            uses_free_email_provider=uses_free_email,
            domain_matches_email=domain_matches,
            verification_status=status,
            available_evidence=available_evidence,
            missing_information=missing_information,
            verification_limitations=limitations,
            company_risk_score=max(0, min(100, risk_points)),
        ),
        indicators,
        positives,
    )
