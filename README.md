# STRIDE Vision API

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-Pytest-0A0)](https://docs.pytest.org/)
[![Azure OpenAI](https://img.shields.io/badge/Azure-OpenAI-0078D4?logo=microsoftazure)](https://learn.microsoft.com/azure/ai-services/openai/)

API that receives an **architecture diagram image**, uses **Azure OpenAI (Vision)** to extract components/flows/trust boundaries, and returns a **STRIDE** threat analysis with a **validated JSON** + **Markdown report** + **risk index**.

> Built for the DIO challenge: Python + FastAPI + Azure OpenAI + prompt engineering (vision).

---

## ✨ Features

- `POST /analyze`: Upload an image or provide an `image_url`
- Vision prompt to extract **elements**, **data flows**, **assumptions**
- STRIDE classification (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege)
- **Pydantic** validation of model output
- **Markdown** report generation
- **Risk index** (0..100) based on severity weights
- Ready-to-use: **Postman collection**, **Dockerfile**, **run.ps1**

---

## 🧱 Project Structure
.
├─ app/
│ ├─ main.py # API endpoints + orchestration
│ ├─ prompts/security.py # system/user prompts for the model
│ ├─ providers/azure_client.py
│ ├─ schemas/stride.py # Pydantic models (validated output)
│ ├─ utils/
│ │ ├─ image_io.py # normalize → PNG + data URI
│ │ ├─ report.py # Markdown renderer
│ │ └─ risk.py # risk index + counters
├─ tests/
│ ├─ conftest.py
│ ├─ test_schema_and_report.py
│ └─ test_endpoint_monkeypatch.py
├─ images/ # (optional) screenshots/diagrams
├─ postman_collection.json
├─ requirements.txt
├─ run.ps1
├─ Dockerfile
├─ .dockerignore
├─ .gitignore
└─ .env.example

---

## ⚙️ Requirements

- Python **3.12+**
- An Azure OpenAI resource (Vision-enabled deployment, e.g. `gpt-5-nano`)
- Internet access for model calls

---

## 🚀 Quickstart

### Windows (PowerShell)

```powershell
# clone your repo first, then:
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# set envs for this session (or use .env + run.ps1)
$env:AZURE_OPENAI_ENDPOINT="https://<your-resource>.openai.azure.com/"
$env:AZURE_OPENAI_API_KEY  ="<your-key>"
$env:AZURE_OPENAI_API_VERSION="2024-10-21"
$env:AZURE_OPENAI_DEPLOYMENT="gpt-5-nano"

uvicorn app.main:app --reload --port 8000
Open: http://127.0.0.1:8000/docs

### Linux/macOS

python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt

export AZURE_OPENAI_ENDPOINT="https://<your-resource>.openai.azure.com/"
export AZURE_OPENAI_API_KEY="<your-key>"
export AZURE_OPENAI_API_VERSION="2024-10-21"
export AZURE_OPENAI_DEPLOYMENT="gpt-5-nano"

uvicorn app.main:app --reload --port 8000

### One-liner (PowerShell) using .env
# fill .env from .env.example, then:
.\run.ps1        # loads .env for the session and starts Uvicorn

### 🔐 Environment Variables

| Variable                   | Example                            | Notes                           |
| -------------------------- | ---------------------------------- | ------------------------------- |
| `AZURE_OPENAI_ENDPOINT`    | `https://myaoai.openai.azure.com/` | Resource endpoint               |
| `AZURE_OPENAI_API_KEY`     | `****`                             | Key from Azure                  |
| `AZURE_OPENAI_API_VERSION` | `2024-10-21`                       | API version                     |
| `AZURE_OPENAI_DEPLOYMENT`  | `gpt-5-nano`                       | **Deployment name** you created |

⚠️ Never commit secrets. .env is in .gitignore.

### 📡 API
GET /health

Liveness probe, returns { ok, deployment }

POST /analyze

form-data:

file: (optional) image upload (PNG/JPG/WEBP)

image_url: (optional) publicly accessible image URL

markdown_only: (optional) true|false → if true, returns only Markdown text

### 200 Response:

200 Response:

{
  "diagram_summary": "1-2 sentence overview",
  "assumptions": ["..."],
  "elements": [
    {"name": "API Gateway", "type": "component"},
    {"name": "User DB", "type": "datastore"}
  ],
  "data_flows": [
    {"from": "Client", "to": "API Gateway", "data": "HTTPS JSON"}
  ],
  "threats": [
    {
      "category": "Information Disclosure",
      "target_type": "flow",
      "target_name": "Client→API Gateway",
      "description": "TLS misconfiguration leading to leakage.",
      "severity": "Medium",
      "mitigations": ["HSTS", "TLS1.2+", "No mixed content"]
    }
  ],
  "report_markdown": "# STRIDE Threat Analysis Report ...",
  "risk_summary": {
    "total_threats": 3,
    "weighted_severity": 9,
    "severity_counts": {"High": 1, "Medium": 1, "Low": 1},
    "category_counts": {"Information Disclosure": 1, "Denial of Service": 1, "Tampering": 1},
    "risk_index": 60
  }
}

Notes: If invalid JSON is produced (rare with JSON mode), API returns 502 with raw text for debugging.

### 🧪 Tests
pytest -q


What’s covered:

Schema validation (Pydantic)

Markdown rendering

Risk summary

Endpoint test with monkeypatch (does not call Azure)

GitHub Actions (optional): .github/workflows/tests.yml
name: tests
on: [push, pull_request]
jobs:
  pytest:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: python -m pip install --upgrade pip
      - run: pip install -r requirements.txt
      - run: pytest -q

🧮 Risk Index

Severity weights: Low=1, Medium=3, High=5

Risk index normalized to 0..100, capping very large lists for stability

Returned in risk_summary together with counts per severity and STRIDE category

🧰 Postman & cURL

Import postman_collection.json and run the requests.

cURL (URL case):

curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "image_url=https://example.com/diagram.png"


cURL (file upload):

curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "file=@images/sample-architecture.png"


Markdown only:

curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "image_url=https://example.com/diagram.png" \
  -F "markdown_only=true"

🐳 Docker
docker build -t stride-vision-api .
docker run -p 8000:8000 --rm \
  -e AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com/" \
  -e AZURE_OPENAI_API_KEY="<key>" \
  -e AZURE_OPENAI_API_VERSION="2024-10-21" \
  -e AZURE_OPENAI_DEPLOYMENT="gpt-5-nano" \
  stride-vision-api


Open: http://127.0.0.1:8000/docs

🖼️ Screenshots (suggested)

Place images in /images and reference them here:

/images/docs.png – FastAPI docs

/images/analyze-response.png – Example response

/images/postman.png – Postman request

![FastAPI Docs](images/docs.png)

⚠️ Caveats / Limitations

Output quality depends on diagram clarity and labels.

Vision + JSON mode is robust, but occasional invalid JSON can occur (API will return 502 with raw payload).

Threat modeling is advisory; always validate with a security engineer before production decisions.
