"""Hybrid ML + Explainable Risk Scoring Engine for JOBTRAP AI."""

from __future__ import annotations

import json
import threading
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np

from app.config import get_settings
from app.database import utc_now_iso
from app.ml.company_verifier import assess_company_info, extract_email_domain
from app.ml.preprocessor import clean_text_for_ml, extract_emails_from_text, extract_urls_from_text
from app.ml.rule_engine import evaluate_text_rules
from app.ml.url_analyzer import analyze_url_statically
from app.schemas.schemas import (
    CompanyAssessmentResult,
    DetectedIndicator,
    ExplainableReport,
    MLModelAssessment,
    PositiveIndicator,
    RiskCategory,
    URLCheckResult,
)


def classify_risk_category(score: int) -> RiskCategory:
    if score <= 29:
        return "LOW RISK"
    if score <= 59:
        return "MEDIUM RISK"
    if score <= 79:
        return "HIGH RISK"
    return "VERY HIGH RISK"


def build_safety_recommendations(
    risk_category: RiskCategory,
    indicators: List[DetectedIndicator],
    url_res: Optional[URLCheckResult] = None,
    company_res: Optional[CompanyAssessmentResult] = None,
) -> List[str]:
    recs: List[str] = []
    codes = {i.code for i in indicators}

    if "PAYMENT_OR_DEPOSIT_REQUEST" in codes:
        recs.append(
            "Do NOT pay any registration fee, security deposit, training charge, or laptop fee. Legitimate employers fund onboarding internally."
        )
    if "SENSITIVE_PII_REQUEST" in codes:
        recs.append(
            "Never share Aadhaar, PAN, passport scans, bank passbooks, or OTPs over WhatsApp, Telegram, or unverified forms."
        )
    if "RECRUITER_FREE_WEBMAIL" in codes or "COMPANY_DOMAIN_EMAIL_MISMATCH" in codes:
        recs.append(
            "Independently look up the company's official website and verify the job opening directly on its official careers page."
        )
    if url_res and url_res.url_provided and url_res.url_risk_score >= 30:
        recs.append(
            "Avoid clicking or entering credentials on the flagged application link. Navigate manually to the employer's official domain."
        )
    if "NO_INTERVIEW_INSTANT_OFFER" in codes or "URGENT_OR_COERCIVE_PRESSURE" in codes:
        recs.append(
            "Ignore artificial countdown deadlines or threats of blacklisting; real HR teams allow time for verification and interviews."
        )
    if company_res and company_res.missing_information:
        recs.append(
            "Contact your college placement cell or verify the employer's corporate registration and LinkedIn presence before proceeding."
        )

    if risk_category in {"HIGH RISK", "VERY HIGH RISK"}:
        recs.append(
            "Report suspicious recruitment messages to your institution's placement office and national cybercrime reporting portal if financial loss was attempted."
        )
    elif risk_category == "MEDIUM RISK":
        recs.append(
            "Proceed with caution: confirm recruiter identity via a verified corporate email and scheduled video/onsite interview."
        )
    else:
        recs.append(
            "Risk indicators are low, but always verify interview invites via official company channels and never share sensitive financial details prematurely."
        )

    return list(dict.fromkeys(recs))


class HybridRiskEngine:
    """Loads saved TF-IDF + Random Forest + XGBoost artifacts with transparent fallback."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.vectorizer = None
        self.rf_model = None
        self.xgb_model = None
        self.metadata: Dict[str, Any] = {}
        self.models_loaded: bool = False
        self.sentence_model = None
        self._scam_proto_emb = None
        self._legit_proto_emb = None
        self._lock = threading.RLock()
        self.load_models()

    def load_models(self) -> None:
        with self._lock:
            model_dir = self.settings.resolved_model_dir
            vec_path = model_dir / "tfidf_vectorizer.joblib"
            rf_path = model_dir / "random_forest_model.joblib"
            xgb_path = model_dir / "xgboost_model.joblib"
            meta_path = model_dir / "model_metadata.json"

            if vec_path.exists() and rf_path.exists() and xgb_path.exists():
                try:
                    self.vectorizer = joblib.load(vec_path)
                    self.rf_model = joblib.load(rf_path)
                    self.xgb_model = joblib.load(xgb_path)
                    if meta_path.exists():
                        self.metadata = json.loads(meta_path.read_text(encoding="utf-8"))
                    self.models_loaded = True
                except Exception as exc:
                    self.models_loaded = False
                    self.metadata = {"load_error": str(exc)}
            else:
                self.models_loaded = False

            if self.settings.enable_sentence_transformers:
                self._try_load_sentence_transformer()

    def _try_load_sentence_transformer(self) -> None:
        try:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(self.settings.sentence_transformer_model)
            scam_prototypes = [
                "Pay registration fee deposit via UPI to confirm your job offer letter immediately without interview",
                "Send Aadhaar PAN bank passbook OTP on WhatsApp urgent hiring guaranteed salary work from home",
            ]
            legit_prototypes = [
                "Join our engineering team to build APIs write unit tests participate in technical interviews and code reviews",
                "Campus internship with mentor resume screening coding assignment and fixed monthly stipend",
            ]
            self.sentence_model = model
            self._scam_proto_emb = model.encode(scam_prototypes, normalize_embeddings=True)
            self._legit_proto_emb = model.encode(legit_prototypes, normalize_embeddings=True)
        except Exception:
            self.sentence_model = None

    def _semantic_risk_score(self, text: str) -> Optional[float]:
        if self.sentence_model is None or self._scam_proto_emb is None or self._legit_proto_emb is None:
            return None
        try:
            emb = self.sentence_model.encode([text[:1500]], normalize_embeddings=True)[0]
            scam_sim = float(np.max(np.dot(self._scam_proto_emb, emb)))
            legit_sim = float(np.max(np.dot(self._legit_proto_emb, emb)))
            # Map relative similarity difference to [0, 1]
            diff = scam_sim - legit_sim
            score = 1.0 / (1.0 + np.exp(-5.0 * diff))
            return round(float(score), 4)
        except Exception:
            return None

    def _predict_ml(self, text: str) -> MLModelAssessment:
        cleaned = clean_text_for_ml(text)
        sem_score = self._semantic_risk_score(text)

        if not self.models_loaded or self.vectorizer is None:
            return MLModelAssessment(
                prediction="Rule-Based Fallback",
                fraud_probability=None,
                confidence_note=(
                    "Trained ML model artifacts were not found; using transparent rule-based, URL, and domain risk analysis."
                ),
                model_source="Rule-Based Fallback (no saved .joblib models loaded)",
                models_used=["Rule-Based Explainable Engine"],
                semantic_similarity_score=sem_score,
                is_demo_model=True,
            )

        X = self.vectorizer.transform([cleaned])
        rf_prob = float(self.rf_model.predict_proba(X)[0][1])
        xgb_prob = float(self.xgb_model.predict_proba(X)[0][1])
        ensemble_prob = 0.5 * rf_prob + 0.5 * xgb_prob
        if sem_score is not None:
            ensemble_prob = 0.42 * rf_prob + 0.43 * xgb_prob + 0.15 * sem_score

        if ensemble_prob >= 0.65:
            pred = "Likely Fraudulent"
        elif ensemble_prob >= 0.38:
            pred = "Suspicious / Review Needed"
        else:
            pred = "Likely Legitimate"

        is_demo = bool(self.metadata.get("is_demo_dataset", True))
        dataset_label = self.metadata.get("dataset_name", "Synthetic Demonstration Dataset")
        models_used = ["TF-IDF Vectorizer", "Random Forest Classifier", "XGBoost Classifier"]
        if sem_score is not None:
            models_used.append(f"SentenceTransformer ({self.settings.sentence_transformer_model})")

        caveat = (
            "Model trained on synthetic demonstration data for academic testing; confidence is NOT a guarantee or measure of real-world accuracy."
            if is_demo
            else "Model probability reflects training dataset patterns and should be treated as an indicator alongside human review, not a guarantee."
        )

        return MLModelAssessment(
            prediction=pred,
            fraud_probability=round(ensemble_prob, 4),
            confidence_note=caveat,
            model_source=dataset_label,
            models_used=models_used,
            rf_fraud_probability=round(rf_prob, 4),
            xgb_fraud_probability=round(xgb_prob, 4),
            semantic_similarity_score=sem_score,
            is_demo_model=is_demo,
        )

    def status(self) -> Dict[str, Any]:
        return {
            "models_loaded": self.models_loaded,
            "model_dir": str(self.settings.resolved_model_dir),
            "dataset_source": self.metadata.get("dataset_name", "None (Rule-Based Fallback active)"),
            "is_demo_model": self.metadata.get("is_demo_dataset", True),
            "sentence_transformers_enabled": self.sentence_model is not None,
            "metadata": self.metadata,
        }

    def _deduplicate_indicators(self, items: List[DetectedIndicator]) -> List[DetectedIndicator]:
        seen = set()
        unique: List[DetectedIndicator] = []
        for item in items:
            key = (item.code, item.matched_text)
            if key not in seen:
                seen.add(key)
                unique.append(item)
        # Sort by impact descending
        unique.sort(key=lambda x: x.score_impact, reverse=True)
        return unique

    def analyze_job_or_internship(self, payload: Dict[str, Any], module: str = "job") -> ExplainableReport:
        analysis_id = f"JT-{uuid.uuid4().hex[:10].upper()}"
        title = payload.get("job_title", "").strip() or "Untitled Opportunity"
        company_name = payload.get("company_name", "").strip() or "Unspecified Company"
        recruiter_info = payload.get("recruiter_info", "").strip()
        salary_details = payload.get("salary_details", "").strip()
        job_location = payload.get("job_location", "").strip()
        eligibility = payload.get("eligibility_requirements", "").strip()
        app_url = payload.get("application_url", "").strip()
        description = payload.get("description", "").strip()

        combined_text = "\n".join(
            part
            for part in [title, company_name, recruiter_info, salary_details, job_location, eligibility, description]
            if part
        )

        # 1. Rule engine
        rule_inds, rule_pos, highlighted, rule_score = evaluate_text_rules(combined_text, module=module)

        # 2. ML Prediction
        ml_res = self._predict_ml(combined_text)

        # 3. URL Analysis (application_url or first URL in description)
        target_url = app_url
        if not target_url:
            extracted_urls = extract_urls_from_text(description)
            target_url = extracted_urls[0] if extracted_urls else ""

        url_res, url_inds, url_pos = analyze_url_statically(target_url)

        # 4. Company & Recruiter Assessment
        recruiter_email = extract_email_domain(recruiter_info)
        full_email = ""
        emails_found = extract_emails_from_text(f"{recruiter_info} {description}")
        if emails_found:
            full_email = emails_found[0]

        company_website = ""
        if url_res.url_provided and url_res.is_valid_safe_url and not url_res.is_shortener and url_res.domain:
            # Only treat application URL domain as putative company domain if not a generic form/shortener
            company_website = f"https://{url_res.domain}"

        company_res, comp_inds, comp_pos = assess_company_info(
            company_name=payload.get("company_name", ""),
            company_website=company_website,
            recruiter_name=recruiter_info,
            recruiter_email=full_email,
        )

        all_inds = self._deduplicate_indicators(rule_inds + url_inds + comp_inds)
        all_pos = rule_pos + url_pos + comp_pos

        # 5. Calibrated Explainable Risk Score (0-100)
        # Combine rule score, ML probability, URL risk, and company risk transparently
        ml_component = (ml_res.fraud_probability * 100.0) if ml_res.fraud_probability is not None else float(rule_score)

        if ml_res.fraud_probability is not None:
            # Strong rule hits (e.g. upfront fee / PII) should never be masked by ML smoothing
            weighted = 0.45 * rule_score + 0.30 * ml_component + 0.15 * url_res.url_risk_score + 0.10 * company_res.company_risk_score
            # Floor by strong deterministic evidence if critical indicators triggered
            critical_boost = sum(i.score_impact for i in all_inds if i.risk_contribution == "Critical")
            raw_score = max(weighted, min(95.0, rule_score * 0.72 + url_res.url_risk_score * 0.25 + critical_boost * 0.2))
        else:
            raw_score = 0.65 * rule_score + 0.20 * url_res.url_risk_score + 0.15 * company_res.company_risk_score

        overall_score = int(round(max(0.0, min(100.0, raw_score))))
        risk_category = classify_risk_category(overall_score)
        recommendations = build_safety_recommendations(risk_category, all_inds, url_res, company_res)

        return ExplainableReport(
            analysis_id=analysis_id,
            analysis_type=module,  # type: ignore[arg-type]
            title=title,
            company_name=company_name,
            overall_risk_score=overall_score,
            risk_category=risk_category,
            ml_assessment=ml_res,
            suspicious_indicators=all_inds,
            positive_indicators=all_pos,
            url_analysis=url_res,
            company_assessment=company_res,
            safety_recommendations=recommendations,
            highlighted_phrases=highlighted,
            analysis_timestamp=utc_now_iso(),
            input_summary={
                "salary_details": salary_details,
                "job_location": job_location,
                "application_url": app_url,
                "recruiter_info": recruiter_info,
                "eligibility_requirements": eligibility,
            },
        )

    def analyze_email(self, payload: Dict[str, Any]) -> ExplainableReport:
        analysis_id = f"JT-{uuid.uuid4().hex[:10].upper()}"
        subject = payload.get("subject", "").strip() or "Recruitment Email Analysis"
        sender_email = payload.get("sender_email", "").strip()
        sender_name = payload.get("sender_name", "").strip()
        company_name = payload.get("company_name", "").strip() or "Unspecified Sender Organization"
        body = payload.get("email_body", "").strip()

        combined = "\n".join(p for p in [subject, sender_name, sender_email, company_name, body] if p)

        rule_inds, rule_pos, highlighted, rule_score = evaluate_text_rules(combined, module="email")
        ml_res = self._predict_ml(combined)

        # Analyze any URLs embedded in email body
        urls = extract_urls_from_text(body)
        if urls:
            url_res, url_inds, url_pos = analyze_url_statically(urls[0])
        else:
            url_res = URLCheckResult(url_provided=False, is_valid_safe_url=False, url_risk_score=0)
            url_inds, url_pos = [], []

        # Analyze sender email & claimed company
        inferred_email = sender_email
        if not inferred_email:
            found = extract_emails_from_text(body)
            if found:
                inferred_email = found[0]

        company_res, comp_inds, comp_pos = assess_company_info(
            company_name=payload.get("company_name", ""),
            company_website=f"https://{url_res.domain}" if url_res.domain and not url_res.is_shortener else "",
            recruiter_name=sender_name,
            recruiter_email=inferred_email,
        )

        # Check sender domain lookalikes if sender_email provided
        if inferred_email and "@" in inferred_email:
            sender_dom = inferred_email.split("@", 1)[1].strip()
            dom_url_res, dom_inds, _ = analyze_url_statically(f"https://{sender_dom}")
            if dom_url_res.lookalike_targets:
                for di in dom_inds:
                    if di.code == "URL_LOOKALIKE_BRAND":
                        comp_inds.append(
                            DetectedIndicator(
                                code="EMAIL_LOOKALIKE_SENDER_DOMAIN",
                                title="Sender Email Uses Lookalike Brand Domain",
                                category="Email Spoofing Indicator",
                                matched_text=sender_dom,
                                explanation=(
                                    f"The sender email domain '{sender_dom}' mimics a well-known brand ({', '.join(dom_url_res.lookalike_targets)})."
                                ),
                                risk_contribution="Critical",
                                score_impact=30,
                            )
                        )

        all_inds = self._deduplicate_indicators(rule_inds + url_inds + comp_inds)
        all_pos = rule_pos + url_pos + comp_pos

        ml_component = (ml_res.fraud_probability * 100.0) if ml_res.fraud_probability is not None else float(rule_score)
        if ml_res.fraud_probability is not None:
            weighted = 0.45 * rule_score + 0.30 * ml_component + 0.15 * url_res.url_risk_score + 0.10 * company_res.company_risk_score
            raw_score = max(weighted, min(95.0, rule_score * 0.75 + url_res.url_risk_score * 0.2))
        else:
            raw_score = 0.65 * rule_score + 0.20 * url_res.url_risk_score + 0.15 * company_res.company_risk_score

        overall_score = int(round(max(0.0, min(100.0, raw_score))))
        risk_category = classify_risk_category(overall_score)
        recommendations = build_safety_recommendations(risk_category, all_inds, url_res, company_res)

        return ExplainableReport(
            analysis_id=analysis_id,
            analysis_type="email",
            title=subject,
            company_name=company_name,
            overall_risk_score=overall_score,
            risk_category=risk_category,
            ml_assessment=ml_res,
            suspicious_indicators=all_inds,
            positive_indicators=all_pos,
            url_analysis=url_res,
            company_assessment=company_res,
            safety_recommendations=recommendations,
            highlighted_phrases=highlighted,
            analysis_timestamp=utc_now_iso(),
            input_summary={
                "sender_email": inferred_email,
                "sender_name": sender_name,
                "extracted_urls": urls[:5],
            },
        )

    def analyze_url(self, payload: Dict[str, Any]) -> ExplainableReport:
        analysis_id = f"JT-{uuid.uuid4().hex[:10].upper()}"
        raw_url = payload.get("url", "").strip()
        context_note = payload.get("context_note", "").strip()

        url_res, url_inds, url_pos = analyze_url_statically(raw_url)
        context_inds, context_pos, highlighted, _ = evaluate_text_rules(context_note, module="job") if context_note else ([], [], [], 0)

        all_inds = self._deduplicate_indicators(url_inds + context_inds)
        all_pos = url_pos + context_pos

        overall_score = url_res.url_risk_score
        risk_category = classify_risk_category(overall_score)
        recommendations = build_safety_recommendations(risk_category, all_inds, url_res, None)

        ml_res = MLModelAssessment(
            prediction="Rule-Based Fallback",
            fraud_probability=round(overall_score / 100.0, 4),
            confidence_note=(
                "URL Scanner evaluates static structural and lexical phishing indicators safely without fetching external pages."
            ),
            model_source="Static Lexical URL Risk Engine",
            models_used=["Safe URL Validator", "Lexical & Lookalike URL Analyzer"],
            is_demo_model=False,
        )

        return ExplainableReport(
            analysis_id=analysis_id,
            analysis_type="url",
            title=f"URL Scan: {url_res.domain or raw_url[:60]}",
            company_name=url_res.domain or "External URL Target",
            overall_risk_score=overall_score,
            risk_category=risk_category,
            ml_assessment=ml_res,
            suspicious_indicators=all_inds,
            positive_indicators=all_pos,
            url_analysis=url_res,
            company_assessment=None,
            safety_recommendations=recommendations,
            highlighted_phrases=highlighted,
            analysis_timestamp=utc_now_iso(),
            input_summary={"url": raw_url, "context_note": context_note},
        )

    def verify_company(self, payload: Dict[str, Any]) -> ExplainableReport:
        analysis_id = f"JT-{uuid.uuid4().hex[:10].upper()}"
        company_name = payload.get("company_name", "").strip()
        company_website = payload.get("company_website", "").strip()
        recruiter_name = payload.get("recruiter_name", "").strip()
        recruiter_email = payload.get("recruiter_email", "").strip()

        comp_res, comp_inds, comp_pos = assess_company_info(
            company_name=company_name,
            company_website=company_website,
            recruiter_name=recruiter_name,
            recruiter_email=recruiter_email,
        )
        url_res, url_inds, url_pos = analyze_url_statically(company_website) if company_website else (
            URLCheckResult(url_provided=False, is_valid_safe_url=False, url_risk_score=0), [], []
        )

        all_inds = self._deduplicate_indicators(comp_inds + url_inds)
        all_pos = comp_pos + url_pos
        overall_score = int(round(max(comp_res.company_risk_score, url_res.url_risk_score * 0.7)))
        risk_category = classify_risk_category(overall_score)
        recommendations = build_safety_recommendations(risk_category, all_inds, url_res, comp_res)

        ml_res = MLModelAssessment(
            prediction="Rule-Based Fallback",
            fraud_probability=round(overall_score / 100.0, 4),
            confidence_note=(
                "Company verification compares submitted domains and recruiter contacts locally; it does not certify official corporate registration."
            ),
            model_source="Domain & Recruiter Consistency Analyzer",
            models_used=["Domain Alignment Checker", "Free Webmail & Spoofing Detector"],
            is_demo_model=False,
        )

        return ExplainableReport(
            analysis_id=analysis_id,
            analysis_type="company",
            title=f"Company Verification: {company_name}",
            company_name=company_name,
            overall_risk_score=overall_score,
            risk_category=risk_category,
            ml_assessment=ml_res,
            suspicious_indicators=all_inds,
            positive_indicators=all_pos,
            url_analysis=url_res if url_res.url_provided else None,
            company_assessment=comp_res,
            safety_recommendations=recommendations,
            highlighted_phrases=[],
            analysis_timestamp=utc_now_iso(),
            input_summary={
                "company_website": company_website,
                "recruiter_name": recruiter_name,
                "recruiter_email": recruiter_email,
            },
        )


_engine_instance: Optional[HybridRiskEngine] = None
_engine_lock = threading.Lock()


def get_risk_engine() -> HybridRiskEngine:
    global _engine_instance
    if _engine_instance is None:
        with _engine_lock:
            if _engine_instance is None:
                _engine_instance = HybridRiskEngine()
    return _engine_instance
