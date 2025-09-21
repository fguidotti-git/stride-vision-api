import json
from app.schemas.stride import StrideReport
from app.utils.report import to_markdown
from app.utils.risk import summarize_risk

SAMPLE = {
  "diagram_summary": "Web app with client, API, DB and external IdP.",
  "assumptions": ["HTTPS enforced at edge", "JWT used for sessions"],
  "elements": [
    {"name": "Client", "type": "actor"},
    {"name": "API Gateway", "type": "component"},
    {"name": "Auth Service", "type": "component"},
    {"name": "User DB", "type": "datastore"}
  ],
  "data_flows": [
    {"from": "Client", "to": "API Gateway", "data": "HTTPS JSON"},
    {"from": "API Gateway", "to": "Auth Service", "data": "Authn/Authz"},
    {"from": "Auth Service", "to": "User DB", "data": "Queries"}
  ],
  "threats": [
    {"category":"Spoofing","target_type":"element","target_name":"Auth Service",
     "description":"Attacker impersonates service identity via stolen keys.",
     "severity":"High","mitigations":["Rotate keys","Use mTLS"]},
    {"category":"Information Disclosure","target_type":"flow","target_name":"ClientAPI Gateway",
     "description":"Sensitive data leakage if TLS misconfigured.",
     "severity":"Medium","mitigations":["HSTS","TLS 1.2+","No mixed content"]},
    {"category":"Denial of Service","target_type":"element","target_name":"API Gateway",
     "description":"Resource exhaustion via high request rate.",
     "severity":"Low","mitigations":["Rate limiting","WAF"]}
  ]
}

def test_schema_validation_and_markdown():
    # Validate via Pydantic
    report = StrideReport.model_validate(SAMPLE)

    # Markdown rendering should include main sections and counts
    md = to_markdown(report)
    assert "# STRIDE Threat Analysis Report" in md
    assert "## Elements" in md
    assert "API Gateway" in md
    assert "## Threat Overview" in md
    assert "Total: **3**" in md

    # Risk summary
    risk = summarize_risk(report)
    assert risk["total_threats"] == 3
    assert risk["severity_counts"]["High"] == 1
    assert 0 <= risk["risk_index"] <= 100
