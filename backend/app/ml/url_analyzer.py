"""Safe, static URL analysis engine for detecting suspicious recruitment links."""

from __future__ import annotations

import ipaddress
import math
import re
from collections import Counter
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse

from app.schemas.schemas import DetectedIndicator, PositiveIndicator, URLCheckResult
from app.utils.security import validate_safe_url


SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly",
    "cutt.ly", "rb.gy", "shorturl.at", "tiny.cc", "rebrand.ly", "bl.ink",
}

SUSPICIOUS_TLDS = {
    ".xyz", ".top", ".club", ".click", ".link", ".work", ".gq", ".tk",
    ".ml", ".cf", ".ga", ".icu", ".buzz", ".monster", ".loan", ".win", ".vip",
}

SUSPICIOUS_URL_KEYWORDS = [
    "verify", "registration", "fee", "deposit", "urgent", "offer-letter",
    "offerletter", "confirm-seat", "pay", "payment", "upi", "selected",
    "login-portal", "account-verify", "bonus", "kit-fee", "guaranteed",
    "free-laptop", "whatsapp", "telegram",
]

KNOWN_BRANDS_AND_PORTALS = [
    "google", "microsoft", "amazon", "infosys", "tcs", "wipro", "accenture",
    "cognizant", "deloitte", "ibm", "oracle", "meta", "apple", "netflix",
    "linkedin", "indeed", "naukri", "internshala", "glassdoor", "workday",
    "greenhouse", "lever", "flipkart", "zoho", "capgemini",
]

HOMOGLYPH_MAP = str.maketrans({
    "0": "o",
    "1": "l",
    "3": "e",
    "4": "a",
    "5": "s",
    "7": "t",
    "@": "a",
    "$": "s",
})


def _shannon_entropy(text: str) -> float:
    if not text:
        return 0.0
    counts = Counter(text)
    total = len(text)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def _levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        return _levenshtein(b, a)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            ins = prev[j + 1] + 1
            del_ = curr[j] + 1
            sub = prev[j] + (ca != cb)
            curr.append(min(ins, del_, sub))
        prev = curr
    return prev[-1]


def _detect_lookalikes(hostname: str) -> List[str]:
    """Detect brand impersonation or homoglyph lookalike patterns in domain labels."""
    labels = [lbl for lbl in hostname.split(".") if lbl and lbl not in {"www", "careers", "jobs", "apply", "hr"}]
    matches: List[str] = []
    for label in labels:
        normalized = label.translate(HOMOGLYPH_MAP)
        for brand in KNOWN_BRANDS_AND_PORTALS:
            # Brand embedded inside composite suspicious label like 'careers-infosys-verify'
            if brand in normalized and label != brand and not hostname.endswith(f"{brand}.com"):
                matches.append(f"{brand} (embedded in '{label}')")
                continue
            # Typosquatting distance 1-2 or homoglyph replacement (e.g., amaz0n -> amazon)
            if normalized == brand and label != brand:
                matches.append(f"{brand} (homoglyph '{label}')")
            elif len(brand) >= 5 and _levenshtein(normalized, brand) == 1 and label != brand:
                matches.append(f"{brand} (typosquat '{label}')")
    return list(dict.fromkeys(matches))


def analyze_url_statically(raw_url: str) -> Tuple[URLCheckResult, List[DetectedIndicator], List[PositiveIndicator]]:
    """
    Perform comprehensive static lexical and structural URL analysis.
    Never opens network connections or accesses private/internal resources.
    """
    indicators: List[DetectedIndicator] = []
    positives: List[PositiveIndicator] = []

    if not raw_url or not raw_url.strip():
        return (
            URLCheckResult(
                url_provided=False,
                is_valid_safe_url=False,
                url_risk_score=0,
                checks_summary=[],
            ),
            indicators,
            positives,
        )

    is_safe, normalized, err = validate_safe_url(raw_url)
    if not is_safe or not normalized:
        indicators.append(
            DetectedIndicator(
                code="URL_BLOCKED_OR_INVALID",
                title="Unsafe or Invalid URL Blocked by Security Policy",
                category="URL Security",
                matched_text=raw_url.strip()[:120],
                explanation=(
                    f"The submitted URL could not be safely validated ({err}). "
                    "Private, local, or non-HTTP(S) links are blocked and treated as high risk."
                ),
                risk_contribution="High",
                score_impact=35,
            )
        )
        return (
            URLCheckResult(
                url_provided=True,
                is_valid_safe_url=False,
                validation_error=err,
                url_risk_score=70,
                checks_summary=[{"check": "Safe URL Policy", "status": "blocked", "detail": err}],
            ),
            indicators,
            positives,
        )

    parsed = urlparse(normalized)
    scheme = parsed.scheme.lower()
    hostname = (parsed.hostname or "").lower()
    full_lower = normalized.lower()
    path_and_query = f"{parsed.path}?{parsed.query}".lower()

    uses_https = scheme == "https"
    checks_summary: List[Dict[str, Any]] = []
    risk_points = 0

    # 1. HTTPS check
    if uses_https:
        checks_summary.append({"check": "HTTPS Encryption", "status": "pass", "detail": "Uses HTTPS scheme."})
        positives.append(
            PositiveIndicator(
                title="HTTPS Scheme Present",
                explanation="The URL uses HTTPS transport encryption, though HTTPS alone does not guarantee legitimacy.",
            )
        )
    else:
        risk_points += 18
        checks_summary.append({"check": "HTTPS Encryption", "status": "warn", "detail": "Uses unencrypted HTTP instead of HTTPS."})
        indicators.append(
            DetectedIndicator(
                code="URL_NO_HTTPS",
                title="Unencrypted HTTP Recruitment Link",
                category="URL Security",
                matched_text=normalized[:120],
                explanation="Legitimate corporate application portals almost always enforce HTTPS to protect applicant data.",
                risk_contribution="Medium",
                score_impact=16,
            )
        )

    # 2. IP-address based URL check
    is_ip = False
    try:
        ipaddress.ip_address(hostname)
        is_ip = True
    except ValueError:
        is_ip = False

    if is_ip:
        risk_points += 35
        checks_summary.append({"check": "IP Host Check", "status": "fail", "detail": f"Uses raw IP address ({hostname})."})
        indicators.append(
            DetectedIndicator(
                code="URL_IP_ADDRESS",
                title="IP Address Used Instead of Domain Name",
                category="URL Security",
                matched_text=hostname,
                explanation="Reputable employers host career portals on registered corporate domains rather than raw IP addresses.",
                risk_contribution="Critical",
                score_impact=32,
            )
        )
    else:
        checks_summary.append({"check": "IP Host Check", "status": "pass", "detail": "Uses a domain name rather than a raw IP."})

    # 3. URL Shortener check
    is_shortener = hostname in SHORTENER_DOMAINS or any(hostname.endswith(f".{d}") for d in SHORTENER_DOMAINS)
    if is_shortener:
        risk_points += 24
        checks_summary.append({"check": "URL Shortener", "status": "warn", "detail": f"Shortened URL service ({hostname}) hides destination."})
        indicators.append(
            DetectedIndicator(
                code="URL_SHORTENER",
                title="Obfuscated URL Shortener Used",
                category="URL Security",
                matched_text=hostname,
                explanation="Shortened links obscure the true destination domain and are frequently used in recruitment phishing campaigns.",
                risk_contribution="High",
                score_impact=22,
            )
        )
    else:
        checks_summary.append({"check": "URL Shortener", "status": "pass", "detail": "Not a known URL shortener."})

    # 4. Subdomain depth check
    parts = [p for p in hostname.split(".") if p]
    subdomain_count = max(len(parts) - 2, 0) if not is_ip else 0
    if subdomain_count >= 3:
        risk_points += 18
        checks_summary.append({"check": "Subdomain Depth", "status": "warn", "detail": f"Excessive subdomains ({subdomain_count})."})
        indicators.append(
            DetectedIndicator(
                code="URL_EXCESSIVE_SUBDOMAINS",
                title="Unusually Deep Subdomain Structure",
                category="URL Security",
                matched_text=hostname,
                explanation="Phishing sites often chain multiple subdomains to imitate official portals while pointing to an unrelated root domain.",
                risk_contribution="Medium",
                score_impact=15,
            )
        )
    else:
        checks_summary.append({"check": "Subdomain Depth", "status": "pass", "detail": f"Normal subdomain count ({subdomain_count})."})

    # 5. Suspicious TLD & Punycode & '@' check
    matched_tlds = [tld for tld in SUSPICIOUS_TLDS if hostname.endswith(tld)]
    if matched_tlds:
        risk_points += 16
        checks_summary.append({"check": "Domain TLD", "status": "warn", "detail": f"Uncommon/high-abuse TLD ({matched_tlds[0]})."})
        indicators.append(
            DetectedIndicator(
                code="URL_SUSPICIOUS_TLD",
                title="High-Risk or Unusual Top-Level Domain",
                category="URL Security",
                matched_text=matched_tlds[0],
                explanation="Low-cost TLDs such as .xyz, .top, or .click are disproportionately seen in disposable scam portals.",
                risk_contribution="Medium",
                score_impact=14,
            )
        )

    if "xn--" in hostname:
        risk_points += 25
        checks_summary.append({"check": "IDN Homograph", "status": "fail", "detail": "Punycode (xn--) detected in domain."})
        indicators.append(
            DetectedIndicator(
                code="URL_PUNYCODE",
                title="Punycode / Internationalized Domain Pattern",
                category="URL Security",
                matched_text=hostname,
                explanation="Punycode domains (xn--) can disguise lookalike characters to spoof trusted company domains.",
                risk_contribution="High",
                score_impact=22,
            )
        )

    if "@" in parsed.netloc:
        risk_points += 25
        checks_summary.append({"check": "Credential/Redirect '@'", "status": "fail", "detail": "'@' symbol detected in authority."})
        indicators.append(
            DetectedIndicator(
                code="URL_AT_SYMBOL",
                title="Deceptive '@' Symbol in URL Authority",
                category="URL Security",
                matched_text=parsed.netloc,
                explanation="An '@' in a URL tricks readers into looking at the text before '@' while the browser navigates to the domain after '@'.",
                risk_contribution="High",
                score_impact=24,
            )
        )

    # 6. Lookalike brand patterns
    lookalikes = _detect_lookalikes(hostname) if not is_ip else []
    if lookalikes:
        risk_points += 30
        checks_summary.append({"check": "Lookalike Patterns", "status": "fail", "detail": f"Possible brand spoofing: {', '.join(lookalikes)}."})
        indicators.append(
            DetectedIndicator(
                code="URL_LOOKALIKE_BRAND",
                title="Potential Lookalike or Brand-Spoofing Domain",
                category="URL Security",
                matched_text=", ".join(lookalikes),
                explanation="The domain resembles or embeds a well-known employer/job portal name in an unofficial domain structure.",
                risk_contribution="Critical",
                score_impact=28,
            )
        )
    else:
        checks_summary.append({"check": "Lookalike Patterns", "status": "pass", "detail": "No obvious brand typosquatting detected."})

    # 7. Suspicious URL keywords
    kw_found = [kw for kw in SUSPICIOUS_URL_KEYWORDS if kw in full_lower]
    if kw_found:
        impact = min(10 + len(kw_found) * 6, 28)
        risk_points += impact
        checks_summary.append({"check": "URL Keywords", "status": "warn", "detail": f"Suspicious tokens: {', '.join(kw_found[:5])}."})
        indicators.append(
            DetectedIndicator(
                code="URL_SUSPICIOUS_KEYWORDS",
                title="Suspicious Terms Inside Application URL",
                category="URL Security",
                matched_text=", ".join(kw_found[:6]),
                explanation="The link contains payment, urgency, or verification keywords rarely found in genuine ATS career links.",
                risk_contribution="High" if len(kw_found) >= 2 else "Medium",
                score_impact=min(impact, 24),
            )
        )
    else:
        checks_summary.append({"check": "URL Keywords", "status": "pass", "detail": "No suspicious payment/urgency URL tokens found."})

    # 8. Excessive hyphens / URL length / high entropy path
    hyphen_count = hostname.count("-")
    if hyphen_count >= 3 or len(normalized) > 110 or _shannon_entropy(path_and_query) > 4.6:
        risk_points += 10
        checks_summary.append({"check": "URL Complexity", "status": "warn", "detail": f"Hyphens: {hyphen_count}, length: {len(normalized)} chars."})
        indicators.append(
            DetectedIndicator(
                code="URL_COMPLEX_STRUCTURE",
                title="Overly Complex or Hyphen-Heavy URL Structure",
                category="URL Security",
                matched_text=hostname,
                explanation="Excessive hyphens or long obfuscated query strings are common in mass-generated phishing landing pages.",
                risk_contribution="Low",
                score_impact=10,
            )
        )

    url_risk_score = max(0, min(100, risk_points))

    if url_risk_score < 20 and uses_https and not is_shortener and not is_ip:
        positives.append(
            PositiveIndicator(
                title="Clean Static URL Structure",
                explanation="No IP host, shortener, punycode, or lookalike brand patterns were detected in static URL inspection.",
            )
        )

    return (
        URLCheckResult(
            url_provided=True,
            is_valid_safe_url=True,
            normalized_url=normalized,
            domain=hostname,
            scheme=scheme,
            uses_https=uses_https,
            is_ip_address=is_ip,
            is_shortener=is_shortener,
            subdomain_count=subdomain_count,
            suspicious_keywords_found=kw_found,
            lookalike_targets=lookalikes,
            url_risk_score=url_risk_score,
            checks_summary=checks_summary,
        ),
        indicators,
        positives,
    )
