from collections import Counter
from typing import Dict
from app.schemas.stride import StrideReport, Severity, Category

def severity_score(sev: Severity) -> int:
    """Map a qualitative severity to a numeric score for lightweight ranking."""
    return {Severity.Low: 1, Severity.Medium: 3, Severity.High: 5}[sev]

def to_markdown(report: StrideReport) -> str:
    """
    Render a concise Markdown report from a validated StrideReport.
    Includes a summary, counts, top risks, and detailed threat list.
    """
    sev_counts = Counter([t.severity for t in report.threats])
    cat_counts = Counter([t.category for t in report.threats])

    top_risks = sorted(report.threats, key=lambda t: severity_score(t.severity), reverse=True)[:5]

    md = []
    md.append(f"# STRIDE Threat Analysis Report")
    md.append("")
    md.append(f"**Summary:** {report.diagram_summary}")
    if report.assumptions:
        md.append("")
        md.append("**Assumptions:**")
        for a in report.assumptions:
            md.append(f"- {a}")

    md.append("")
    md.append("## Elements")
    if report.elements:
        for el in report.elements:
            md.append(f"- **{el.name}** ({el.type})")
    else:
        md.append("- (none detected)")

    md.append("")
    md.append("## Data Flows")
    if report.data_flows:
        for df in report.data_flows:
            md.append(f"- {df.from_}  {df.to}  {df.data}")
    else:
        md.append("- (none detected)")

    md.append("")
    md.append("## Threat Overview")
    md.append(f"- Total: **{len(report.threats)}**")
    md.append(f"- Severity counts: High={sev_counts.get(Severity.High,0)}, Medium={sev_counts.get(Severity.Medium,0)}, Low={sev_counts.get(Severity.Low,0)}")
    if cat_counts:
        md.append("- By category:")
        for cat, c in cat_counts.items():
            md.append(f"  - {cat.value}: {c}")

    md.append("")
    md.append("## Top Risks (by severity)")
    if top_risks:
        for t in top_risks:
            md.append(f"- **{t.severity.value}**  *{t.category.value}* on **{t.target_type.value} {t.target_name}**: {t.description}")
    else:
        md.append("- (no threats)")

    md.append("")
    md.append("## Detailed Threats")
    if report.threats:
        for i, t in enumerate(report.threats, start=1):
            md.append(f"### {i}. {t.category.value}  {t.severity.value}")
            md.append(f"- **Target:** {t.target_type.value} {t.target_name}")
            md.append(f"- **Description:** {t.description}")
            if t.mitigations:
                md.append(f"- **Mitigations:**")
                for m in t.mitigations:
                    md.append(f"  - {m}")
            md.append("")
    else:
        md.append("- (no threats listed)")

    return "\n".join(md)
