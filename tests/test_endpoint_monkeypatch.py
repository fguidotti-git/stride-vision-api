import json
import app.main as main
from fastapi.testclient import TestClient

SAMPLE = {
  "diagram_summary": "Simple 3-tier web app.",
  "assumptions": [],
  "elements": [
    {"name": "Client", "type": "actor"},
    {"name": "Web API", "type": "component"},
    {"name": "DB", "type": "datastore"}
  ],
  "data_flows": [
    {"from": "Client", "to": "Web API", "data": "HTTPS"},
    {"from": "Web API", "to": "DB", "data": "SQL"}
  ],
  "threats": [
    {"category":"Tampering","target_type":"flow","target_name":"ClientWeb API",
     "description":"Request manipulation due to missing integrity checks.",
     "severity":"Medium","mitigations":["Input validation","Sign requests"]},
  ]
}

def fake_azure_vision_complete(_parts):
    # Return strict JSON as a string (mimics model JSON-mode output)
    return json.dumps(SAMPLE)

def test_analyze_endpoint_monkeypatched(monkeypatch):
    monkeypatch.setattr(main, "azure_vision_complete", fake_azure_vision_complete)
    client = TestClient(main.app)
    r = client.post("/analyze", data={"image_url":"https://example.com/diagram.png"})
    assert r.status_code == 200
    data = r.json()
    assert data["diagram_summary"].startswith("Simple 3-tier")
    assert "report_markdown" in data
    assert data["risk_summary"]["total_threats"] == 1
