"""Dashboard statistics, analysis history, report retrieval, and PDF export endpoints."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.database import get_db
from app.ml.predictor import get_risk_engine
from app.ml.report_generator import generate_report_pdf
from app.utils.security import get_current_user


router = APIRouter(prefix="/api", tags=["Dashboard & Reports"])


@router.get("/dashboard/stats")
def get_dashboard_stats(current_user: dict = Depends(get_current_user)) -> Dict[str, Any]:
    db = get_db()
    user_id = current_user["user_id"]
    reports = db.get_collection("Reports").find(
        {"user_id": user_id},
        sort_field="created_at",
        descending=True,
        limit=1000,
    )

    total_analyzed = len(reports)
    low_risk = sum(1 for r in reports if r.get("risk_category") == "LOW RISK")
    medium_risk = sum(1 for r in reports if r.get("risk_category") == "MEDIUM RISK")
    high_risk = sum(1 for r in reports if r.get("risk_category") == "HIGH RISK")
    very_high_risk = sum(1 for r in reports if r.get("risk_category") == "VERY HIGH RISK")

    potentially_suspicious = medium_risk + high_risk + very_high_risk
    high_and_very_high = high_risk + very_high_risk

    risk_distribution = [
        {"name": "Low Risk", "value": low_risk, "color": "#10B981"},
        {"name": "Medium Risk", "value": medium_risk, "color": "#F59E0B"},
        {"name": "High Risk", "value": high_risk, "color": "#F97316"},
        {"name": "Very High Risk", "value": very_high_risk, "color": "#EF4444"},
    ]

    # Activity grouped by date (YYYY-MM-DD)
    by_date: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"total": 0, "low": 0, "suspicious": 0}
    )
    type_counts: Counter = Counter()
    indicator_counts: Counter = Counter()

    for r in reports:
        date_str = str(r.get("created_at", ""))[:10] or "Unknown"
        by_date[date_str]["total"] += 1
        if r.get("risk_category") == "LOW RISK":
            by_date[date_str]["low"] += 1
        else:
            by_date[date_str]["suspicious"] += 1

        type_counts[r.get("analysis_type", "job")] += 1
        for ind in r.get("suspicious_indicators") or []:
            title = ind.get("title")
            if title:
                indicator_counts[title] += 1

    activity_series = [
        {"date": d, **vals} for d, vals in sorted(by_date.items())
    ][-14:]

    indicator_frequency = [
        {"indicator": name, "count": count}
        for name, count in indicator_counts.most_common(7)
    ]

    recent_history = [
        {
            "analysis_id": r.get("analysis_id"),
            "analysis_type": r.get("analysis_type"),
            "title": r.get("title"),
            "company_name": r.get("company_name"),
            "overall_risk_score": r.get("overall_risk_score"),
            "risk_category": r.get("risk_category"),
            "ml_prediction": (r.get("ml_assessment") or {}).get("prediction"),
            "created_at": r.get("created_at"),
        }
        for r in reports[:8]
    ]

    return {
        "kpis": {
            "total_analyzed": total_analyzed,
            "potentially_suspicious": potentially_suspicious,
            "low_risk_opportunities": low_risk,
            "high_risk_opportunities": high_and_very_high,
            "medium_risk_count": medium_risk,
            "high_risk_count": high_risk,
            "very_high_risk_count": very_high_risk,
        },
        "risk_distribution": risk_distribution,
        "activity_series": activity_series,
        "indicator_frequency": indicator_frequency,
        "module_breakdown": [
            {"module": k.upper(), "count": v} for k, v in type_counts.items()
        ],
        "recent_history": recent_history,
    }


@router.get("/history")
def get_analysis_history(
    analysis_type: Optional[str] = None,
    risk_category: Optional[str] = None,
    limit: int = 100,
    current_user: dict = Depends(get_current_user),
) -> Dict[str, Any]:
    db = get_db()
    query: Dict[str, Any] = {"user_id": current_user["user_id"]}
    if analysis_type and analysis_type != "all":
        query["analysis_type"] = analysis_type
    if risk_category and risk_category != "all":
        query["risk_category"] = risk_category

    reports = db.get_collection("Reports").find(
        query,
        sort_field="created_at",
        descending=True,
        limit=min(limit, 500),
    )

    items = [
        {
            "analysis_id": r.get("analysis_id"),
            "analysis_type": r.get("analysis_type"),
            "title": r.get("title"),
            "company_name": r.get("company_name"),
            "overall_risk_score": r.get("overall_risk_score"),
            "risk_category": r.get("risk_category"),
            "ml_prediction": (r.get("ml_assessment") or {}).get("prediction"),
            "indicator_count": len(r.get("suspicious_indicators") or []),
            "analysis_timestamp": r.get("analysis_timestamp") or r.get("created_at"),
        }
        for r in reports
    ]
    return {"items": items, "total": len(items)}


@router.get("/history/{analysis_id}")
def get_history_detail(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
) -> Dict[str, Any]:
    db = get_db()
    report = db.get_collection("Reports").find_one(
        {"analysis_id": analysis_id, "user_id": current_user["user_id"]}
    )
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis record not found.",
        )
    report.pop("_id", None)
    return report


@router.delete("/history/{analysis_id}")
def delete_history_item(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
) -> Dict[str, Any]:
    db = get_db()
    query = {"analysis_id": analysis_id, "user_id": current_user["user_id"]}
    deleted_reports = db.get_collection("Reports").delete_many(query)
    if deleted_reports == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis record not found.",
        )
    for col in ("JobAnalyses", "EmailAnalyses", "URLAnalyses"):
        db.get_collection(col).delete_many(query)

    return {"deleted": True, "analysis_id": analysis_id}


@router.get("/reports/{analysis_id}")
def get_report(
    analysis_id: str,
    format: str = "json",
    current_user: dict = Depends(get_current_user),
):
    db = get_db()
    report = db.get_collection("Reports").find_one(
        {"analysis_id": analysis_id, "user_id": current_user["user_id"]}
    )
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )
    report.pop("_id", None)
    if format.lower() == "pdf":
        pdf_bytes = generate_report_pdf(report)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="JOBTRAP-Report-{analysis_id}.pdf"'
            },
        )
    return report


@router.get("/reports/{analysis_id}/pdf")
def download_report_pdf(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
):
    db = get_db()
    report = db.get_collection("Reports").find_one(
        {"analysis_id": analysis_id, "user_id": current_user["user_id"]}
    )
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )
    report.pop("_id", None)
    pdf_bytes = generate_report_pdf(report)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="JOBTRAP-Report-{analysis_id}.pdf"'
        },
    )


@router.get("/system/status")
def get_system_status(current_user: dict = Depends(get_current_user)) -> Dict[str, Any]:
    db = get_db()
    engine = get_risk_engine()
    return {
        "database": db.status(),
        "ml_engine": engine.status(),
    }
