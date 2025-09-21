from collections import Counter
from typing import Dict, Any
from app.schemas.stride import StrideReport, Severity, Category

SEVERITY_WEIGHTS = {Severity.Low: 1, Severity.Medium: 3, Severity.High: 5}

def summarize_risk(report: StrideReport) -> Dict[str, Any]:
    """
    Compute a lightweight risk summary:
    - counts per severity and per STRIDE category
    - weighted severity sum
    - a 0..100 risk_index normalized (caps very large threat lists)
    """
    sev_counts = Counter([t.severity for t in report.threats])
    cat_counts = Counter([t.category for t in report.threats])
    total = len(report.threats)
    weighted = sum(SEVERITY_WEIGHTS[t.severity] for t in report.threats)

    if total == 0:
        index = 0
    else:
        # Max weight per item is 5 (High). Cap at 20 items to avoid runaway scaling.
        max_weight = 5 * min(total, 20)
        index = int(round(100 * min(weighted, max_weight) / max_weight))

    # Make keys JSON-friendly (strings)
    sev_counts_str = {k.value: v for k, v in sev_counts.items()}
    cat_counts_str = {k.value: v for k, v in cat_counts.items()}

    return {
        "total_threats": total,
        "weighted_severity": weighted,
        "severity_counts": sev_counts_str,
        "category_counts": cat_counts_str,
        "risk_index": index
    }
