"""Professional Explainable AI PDF Report generator using ReportLab."""

from __future__ import annotations

from io import BytesIO
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


RISK_COLORS = {
    "LOW RISK": colors.HexColor("#10B981"),
    "MEDIUM RISK": colors.HexColor("#F59E0B"),
    "HIGH RISK": colors.HexColor("#F97316"),
    "VERY HIGH RISK": colors.HexColor("#EF4444"),
}


def _safe_text(val: Any) -> str:
    text = str(val or "")
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def generate_report_pdf(report: Dict[str, Any]) -> bytes:
    """Render an ExplainableReport dict into a polished PDF document."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title=f"JOBTRAP AI Report - {report.get('analysis_id', '')}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "JobtrapTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "JobtrapSubtitle",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "JobtrapSection",
        parent=styles["Heading2"],
        fontSize=12.5,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "JobtrapBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=4,
    )
    muted_style = ParagraphStyle(
        "JobtrapMuted",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=4,
    )

    story: List[Any] = []

    # Header
    story.append(Paragraph("JOBTRAP AI — Explainable Fraud Risk Report", title_style))
    story.append(
        Paragraph(
            "Detect Fake Jobs Before They Trap You. | Automated Recruitment &amp; URL Risk Assessment",
            subtitle_style,
        )
    )

    risk_cat = report.get("risk_category", "LOW RISK")
    badge_color = RISK_COLORS.get(risk_cat, colors.HexColor("#3B82F6"))
    ml = report.get("ml_assessment") or {}
    ml_pred = ml.get("prediction", "N/A")
    ml_prob = ml.get("fraud_probability")
    prob_str = f"{round(ml_prob * 100, 1)}%" if isinstance(ml_prob, (int, float)) else "N/A"

    # 1-6, 12 Summary Metadata Table
    summary_rows = [
        ["Analysis ID", _safe_text(report.get("analysis_id", "")), "Analysis Type", _safe_text(str(report.get("analysis_type", "")).upper())],
        ["Title", _safe_text(report.get("title", "")), "Company / Target", _safe_text(report.get("company_name", ""))],
        ["Overall Risk Score", f"{report.get('overall_risk_score', 0)} / 100", "Risk Category", _safe_text(risk_cat)],
        ["ML Prediction", _safe_text(ml_pred), "Model Confidence", _safe_text(prob_str)],
        ["Model Source", _safe_text(ml.get("model_source", "N/A")), "Timestamp (UTC)", _safe_text(report.get("analysis_timestamp", ""))],
    ]
    summary_table = Table(summary_rows, colWidths=[1.35 * inch, 2.25 * inch, 1.35 * inch, 2.25 * inch])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F1F5F9")),
                ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#F1F5F9")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (3, 2), (3, 2), badge_color),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTNAME", (3, 2), (3, 2), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 6))
    if ml.get("confidence_note"):
        story.append(Paragraph(f"<i>Note: {_safe_text(ml['confidence_note'])}</i>", muted_style))

    # 7-8 Suspicious Indicators & Explanations
    story.append(Paragraph("Detected Suspicious Indicators &amp; Explanations", section_style))
    indicators = report.get("suspicious_indicators") or []
    if indicators:
        ind_rows = [["Indicator & Matched Signal", "Severity", "Impact", "Explanation"]]
        for ind in indicators:
            matched = f"<br/><i>Matched: {_safe_text(ind.get('matched_text'))}</i>" if ind.get("matched_text") else ""
            ind_rows.append(
                [
                    Paragraph(f"<b>{_safe_text(ind.get('title'))}</b>{matched}", body_style),
                    Paragraph(_safe_text(ind.get("risk_contribution", "")), body_style),
                    Paragraph(f"+{ind.get('score_impact', 0)}", body_style),
                    Paragraph(_safe_text(ind.get("explanation", "")), body_style),
                ]
            )
        ind_table = Table(ind_rows, colWidths=[2.3 * inch, 0.8 * inch, 0.65 * inch, 3.45 * inch], repeatRows=1)
        ind_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8.8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(ind_table)
    else:
        story.append(Paragraph("No high-risk suspicious indicators were triggered by the rule or URL engines.", body_style))

    # Positive indicators
    positives = report.get("positive_indicators") or []
    if positives:
        story.append(Paragraph("Positive / Legitimacy Signals", section_style))
        for p in positives:
            story.append(Paragraph(f"&bull; <b>{_safe_text(p.get('title'))}:</b> {_safe_text(p.get('explanation'))}", body_style))

    # 9 URL Analysis Results
    url_res = report.get("url_analysis")
    if url_res and url_res.get("url_provided"):
        story.append(Paragraph("URL Security Analysis", section_style))
        story.append(
            Paragraph(
                f"<b>Target URL:</b> {_safe_text(url_res.get('normalized_url') or url_res.get('validation_error') or 'N/A')} | "
                f"<b>URL Risk Score:</b> {url_res.get('url_risk_score', 0)}/100 | "
                f"<b>HTTPS:</b> {'Yes' if url_res.get('uses_https') else 'No'} | "
                f"<b>Shortener:</b> {'Yes' if url_res.get('is_shortener') else 'No'}",
                body_style,
            )
        )
        if url_res.get("disclaimer"):
            story.append(Paragraph(f"<i>{_safe_text(url_res['disclaimer'])}</i>", muted_style))

    # 10 Company Information Assessment
    comp = report.get("company_assessment")
    if comp:
        story.append(Paragraph("Company &amp; Recruiter Assessment", section_style))
        story.append(
            Paragraph(
                f"<b>Status:</b> {_safe_text(comp.get('verification_status'))} | "
                f"<b>Website Domain:</b> {_safe_text(comp.get('website_domain') or 'Not Provided')} | "
                f"<b>Recruiter Email Domain:</b> {_safe_text(comp.get('recruiter_email_domain') or 'Not Provided')}",
                body_style,
            )
        )
        for ev in comp.get("available_evidence") or []:
            story.append(Paragraph(f"&bull; Evidence: {_safe_text(ev)}", body_style))
        for miss in comp.get("missing_information") or []:
            story.append(Paragraph(f"&bull; Missing: {_safe_text(miss)}", body_style))
        for lim in comp.get("verification_limitations") or []:
            story.append(Paragraph(f"<i>Limitation: {_safe_text(lim)}</i>", muted_style))

    # 11 Safety Recommendations
    story.append(Paragraph("Recommended Safety Actions", section_style))
    for rec in report.get("safety_recommendations") or []:
        story.append(Paragraph(f"&bull; {_safe_text(rec)}", body_style))

    doc.build(story)
    return buffer.getvalue()
