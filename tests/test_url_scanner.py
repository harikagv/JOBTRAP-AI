"""Unit tests for safe static URL analysis and security policy enforcement."""

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.ml.url_analyzer import analyze_url_statically  # noqa: E402
from app.utils.security import validate_safe_url  # noqa: E402


def test_blocks_private_and_local_urls():
    for dangerous in [
        "http://localhost:8000/admin",
        "http://127.0.0.1/login",
        "http://192.168.1.10/pay",
        "http://10.0.0.5/internal",
        "http://169.254.169.254/latest/meta-data",
        "javascript:alert(1)",
        "file:///etc/passwd",
        "http://intranet.internal/jobs",
    ]:
        is_safe, _, err = validate_safe_url(dangerous)
        assert is_safe is False, f"Expected blocked URL: {dangerous}"
        assert err is not None


def test_flags_suspicious_recruitment_url():
    res, inds, _ = analyze_url_statically(
        "http://careers-infosys-verify-offer.login-portal.xyz/apply/registration-fee"
    )
    assert res.is_valid_safe_url is True
    assert res.uses_https is False
    assert res.url_risk_score >= 60
    codes = {i.code for i in inds}
    assert "URL_NO_HTTPS" in codes
    assert "URL_SUSPICIOUS_TLD" in codes
    assert "URL_LOOKALIKE_BRAND" in codes
    assert "URL_SUSPICIOUS_KEYWORDS" in codes


def test_flags_shortener_and_ip_urls():
    short_res, short_inds, _ = analyze_url_statically("http://bit.ly/urgent-job-offer")
    assert short_res.is_shortener is True
    assert any(i.code == "URL_SHORTENER" for i in short_inds)

    ip_res, ip_inds, _ = analyze_url_statically("http://93.184.216.34/intern-register?pay=true")
    assert ip_res.is_ip_address is True
    assert any(i.code == "URL_IP_ADDRESS" for i in ip_inds)


def test_clean_corporate_https_url_is_low_risk():
    res, _, positives = analyze_url_statically("https://careers.northstarcloud.com/jobs/backend-engineer")
    assert res.is_valid_safe_url is True
    assert res.uses_https is True
    assert res.url_risk_score < 20
    assert len(positives) >= 1
