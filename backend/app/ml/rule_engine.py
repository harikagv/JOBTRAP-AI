"""Explainable rule-based indicator engine for jobs, internships, and recruitment emails."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple

from app.ml.preprocessor import extract_lexical_stats
from app.schemas.schemas import DetectedIndicator, PositiveIndicator


@dataclass(frozen=True)
class RuleDefinition:
    code: str
    title: str
    category: str
    patterns: Tuple[str, ...]
    explanation: str
    risk_contribution: str  # Low | Medium | High | Critical
    score_impact: int
    modules: Tuple[str, ...] = ("job", "internship", "email")


SUSPICIOUS_RULES: Tuple[RuleDefinition, ...] = (
    RuleDefinition(
        code="PAYMENT_OR_DEPOSIT_REQUEST",
        title="Upfront Fee, Deposit, or Payment Request",
        category="Financial Fraud Indicator",
        patterns=(
            r"\b(?:registration|processing|training|application|onboarding|kit|security|verification|document|refundable)\s+(?:fee|fees|deposit|charges?|amount)\b",
            r"\b(?:pay|transfer|send|deposit)\s+(?:rs\.?|inr|\$|usd|eur)?\s*\d[\d,]*(?:\.\d+)?\b",
            r"\b(?:upi|gift\s*card|crypto|bitcoin|paytm|gpay|phonepe)\b.{0,40}\b(?:fee|deposit|pay|verify|transfer|registration)\b",
            r"\bfee\s+to\s+(?:secure|confirm|activate|receive)\b",
        ),
        explanation=(
            "Legitimate employers and internship providers generally do not require candidates to pay registration fees, "
            "security deposits, or equipment charges to secure a role."
        ),
        risk_contribution="Critical",
        score_impact=36,
    ),
    RuleDefinition(
        code="SENSITIVE_PII_REQUEST",
        title="Premature Request for Sensitive Personal or Banking Info",
        category="Identity Theft / PII Risk",
        patterns=(
            r"\b(?:aadhaar|aadhar|pan\s*card|ssn|social\s+security|passport\s*(?:copy|number)|bank\s*(?:account|passbook|details)|credit\s*card|debit\s*card|otp\s*(?:verification|screenshot)|cvv)\b",
        ),
        explanation=(
            "Requesting government IDs, bank account numbers, passbooks, or OTPs prior to verified onboarding "
            "exposes candidates to identity theft and financial fraud."
        ),
        risk_contribution="Critical",
        score_impact=30,
    ),
    RuleDefinition(
        code="NO_INTERVIEW_INSTANT_OFFER",
        title="Instant Selection / No-Interview Job Offer Claim",
        category="Suspicious Recruitment Process",
        patterns=(
            r"\b(?:no\s+(?:technical\s+)?interview(?:\s+(?:needed|required))?|without\s+interview|direct\s+(?:offer|selection)|instant\s+(?:selection|offer)|100%\s+(?:selection|placement|job)\s+guaranteed|assured\s+(?:job|placement))\b",
            r"\b(?:offer\s+letter\s+issued\s+within\s+\d+\s*(?:min|minute|hour)s?)\b",
        ),
        explanation=(
            "Authentic hiring involves structured screening and interviews. Promising guaranteed placement or instant "
            "offer letters without evaluation is a classic bait tactic."
        ),
        risk_contribution="High",
        score_impact=22,
    ),
    RuleDefinition(
        code="URGENT_OR_COERCIVE_PRESSURE",
        title="Artificial Urgency or Threatening Deadline Language",
        category="Social Engineering / Urgency",
        patterns=(
            r"\b(?:urgent\s+hiring|apply\s+within\s+\d+\s*hours?|limited\s+slots?\s+left|before\s+tonight|seat\s+will\s+be\s+cancelled|permanent\s+blacklisting|last\s+chance|act\s+now|final\s+selection\s+notice)\b",
        ),
        explanation=(
            "Scammers manufacture extreme time pressure or threaten blacklisting to rush victims into paying or sharing data before verifying."
        ),
        risk_contribution="High",
        score_impact=16,
    ),
    RuleDefinition(
        code="UNREALISTIC_COMPENSATION",
        title="Unrealistic Salary or Stipend Promises for Minimal Effort",
        category="Misleading Compensation",
        patterns=(
            r"\b(?:\$\s*[3-9],?\d{3}|\$\s*\d{2,},?\d{3}|rs\.?\s*[5-9]\d,000|inr\s*[5-9]\d,000)\s*/?\s*(?:week|month)\b.{0,45}\b(?:2\s*hours?|part\s*time|work\s*from\s*home|no\s*experience|fresher)\b",
            r"\b(?:earn|make)\s+(?:\$|rs\.?|inr)\s*\d[\d,]+\s*(?:daily|per\s*day|weekly|monthly)\b.{0,40}\b(?:home|hours?|easy|simple|typing|data\s*entry)\b",
            r"\bguaranteed\s+(?:salary|stipend|income)\b",
        ),
        explanation=(
            "Exceptionally high pay or stipends promised for low-effort, no-experience remote tasks strongly correlate with advance-fee or task scams."
        ),
        risk_contribution="High",
        score_impact=20,
    ),
    RuleDefinition(
        code="UNPROFESSIONAL_MESSAGING_CHANNELS",
        title="Recruitment Conducted Over WhatsApp or Telegram",
        category="Unverified Communication Channel",
        patterns=(
            r"\b(?:whatsapp|telegram)\s*(?::|at|on|number|id|@)?\s*(?:\+?\d[\d\s-]{7,}|@[a-zA-Z0-9_]+)?\b",
            r"\bcontact\s+(?:hr|recruiter)\s+on\s+(?:whatsapp|telegram)\b",
        ),
        explanation=(
            "Official HR and campus hiring teams communicate through verifiable corporate email and applicant tracking portals rather than personal WhatsApp/Telegram handles."
        ),
        risk_contribution="Medium",
        score_impact=14,
    ),
    RuleDefinition(
        code="CERTIFICATE_OR_REFERRAL_TRAP",
        title="Paid Certificate Promise or Referral Quota Requirement",
        category="Internship Scam Pattern",
        patterns=(
            r"\b(?:iso[-\s]?verified\s+(?:internship\s+)?certificate|assured\s+mnc\s+job\s+certificate|guaranteed\s+certificate)\b",
            r"\brefer\s+\d+\s+(?:friends|classmates|students)\b",
        ),
        explanation=(
            "Fraudulent internship ads often market paid 'ISO-verified' certificates or force students to refer peers to waive fees."
        ),
        risk_contribution="High",
        score_impact=20,
        modules=("job", "internship", "email"),
    ),
    RuleDefinition(
        code="VAGUE_EVERYONE_ELIGIBLE",
        title="Overly Broad or Misleading Eligibility Claims",
        category="Eligibility Anomaly",
        patterns=(
            r"\b(?:10th\s*/?\s*12th\s*pass|no\s+skills?\s+needed|anyone\s+can\s+apply|all\s+branches?\s+no\s+criteria)\b.{0,50}\b(?:software|ai|ml|mnc|lpa|executive|analyst)\b",
        ),
        explanation=(
            "Claiming specialized technical or high-paying corporate roles require zero qualifications or screening is a common indicator of deceptive listings."
        ),
        risk_contribution="Medium",
        score_impact=12,
    ),
)


POSITIVE_PATTERNS: Tuple[Tuple[str, str, str], ...] = (
    (
        r"\b(?:never\s+charges?\s+any\s+fee|no\s+fee\s+at\s+any\s+stage|free\s+of\s+cost)\b",
        "Explicit No-Fee Recruitment Policy",
        "The posting explicitly states that candidates are not charged fees during recruitment.",
    ),
    (
        r"\b(?:technical\s+interview|coding\s+assessment|resume\s+screening|hiring\s+manager|take-home|code\s+review)\b",
        "Structured Multi-Stage Selection Process",
        "The posting describes a realistic technical screening and interview workflow.",
    ),
    (
        r"\b(?:git|sql|python|react|fastapi|pytest|scikit-learn|pandas|docker|kubernetes|rest\s+api)\b",
        "Concrete Role-Specific Technical Responsibilities",
        "The description specifies verifiable technical tools and realistic day-to-day duties.",
    ),
)


def evaluate_text_rules(
    combined_text: str,
    module: str = "job",
) -> Tuple[List[DetectedIndicator], List[PositiveIndicator], List[Dict[str, str]], int]:
    """
    Evaluate text against explainable fraud rules and positive legitimacy signals.

    Returns (suspicious_indicators, positive_indicators, highlighted_phrases, rule_score_0_to_100).
    """
    indicators: List[DetectedIndicator] = []
    positives: List[PositiveIndicator] = []
    highlighted: List[Dict[str, str]] = []
    total_impact = 0

    text = combined_text or ""

    for rule in SUSPICIOUS_RULES:
        if module not in rule.modules:
            continue
        matched_snippets: List[str] = []
        for pat in rule.patterns:
            for match in re.finditer(pat, text, flags=re.IGNORECASE | re.DOTALL):
                snippet = re.sub(r"\s+", " ", match.group(0)).strip()
                if snippet and snippet not in matched_snippets:
                    matched_snippets.append(snippet[:140])
        if matched_snippets:
            indicators.append(
                DetectedIndicator(
                    code=rule.code,
                    title=rule.title,
                    category=rule.category,
                    matched_text=matched_snippets[0],
                    explanation=rule.explanation,
                    risk_contribution=rule.risk_contribution,
                    score_impact=rule.score_impact,
                )
            )
            total_impact += rule.score_impact
            for snip in matched_snippets[:2]:
                highlighted.append(
                    {
                        "phrase": snip,
                        "reason": rule.explanation,
                        "severity": rule.risk_contribution,
                        "category": rule.category,
                    }
                )

    # Check lexical unprofessional formatting signals (excessive ALL CAPS or '!!!')
    stats = extract_lexical_stats(text)
    if stats["exclamation_count"] >= 4 or (stats["word_count"] >= 15 and stats["uppercase_ratio"] > 0.35):
        indicators.append(
            DetectedIndicator(
                code="UNPROFESSIONAL_FORMATTING",
                title="Unprofessional Tone (Excessive Punctuation or Capitalization)",
                category="Communication Quality",
                matched_text=(
                    f"{int(stats['exclamation_count'])} exclamation marks, "
                    f"{int(stats['uppercase_ratio'] * 100)}% uppercase"
                ),
                explanation="Excessive exclamation marks and all-caps shouting are atypical of genuine corporate recruitment communications.",
                risk_contribution="Low",
                score_impact=8,
            )
        )
        total_impact += 8

    # Positive signals
    for pat, title, explanation in POSITIVE_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            positives.append(PositiveIndicator(title=title, explanation=explanation))

    rule_score = max(0, min(100, total_impact))
    return indicators, positives, highlighted, rule_score
