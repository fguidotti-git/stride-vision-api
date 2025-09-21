import json
import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from app.providers.azure_client import get_client
from app.utils.image_io import normalize_image_to_png_bytes, to_data_uri_png
from app.prompts.security import SYSTEM_ANALYST, USER_INSTRUCTIONS
from app.schemas.stride import StrideReport
from app.utils.report import to_markdown
from app.utils.risk import summarize_risk

DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5-nano")

app = FastAPI(title="Architecture  STRIDE API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"]
)

@app.get("/health")
def health():
    return {"ok": True, "deployment": DEPLOYMENT}

def _build_content_parts(file: UploadFile | None, image_url: str | None):
    parts = [{"type": "text", "text": USER_INSTRUCTIONS}]
    if file:
        raw = file.file.read()
        png_bytes = normalize_image_to_png_bytes(raw)
        parts.append({"type": "image_url", "image_url": {"url": to_data_uri_png(png_bytes)}})
    elif image_url:
        parts.append({"type": "image_url", "image_url": {"url": image_url}})
    return parts

def azure_vision_complete(content_parts):
    """
    Thin wrapper to call Azure OpenAI Chat Completions (vision).
    Kept separate to enable easy monkeypatching in tests.
    """
    client = get_client()
    resp = client.chat.completions.create(
        model=DEPLOYMENT,
        response_format={"type": "json_object"},
        temperature=0.2,
        messages=[
            {"role": "system", "content": SYSTEM_ANALYST},
            {"role": "user", "content": content_parts},
        ],
    )
    return resp.choices[0].message.content

@app.post("/analyze")
async def analyze_architecture(
    file: UploadFile = File(None, description="Architecture diagram (PNG/JPG/WEBP)"),
    image_url: str | None = Form(default=None, description="External image URL (optional)"),
    markdown_only: bool = Form(default=False, description="If true, returns only Markdown text")
):
    if not file and not image_url:
        raise HTTPException(status_code=400, detail="Provide an image file or image_url.")

    content_parts = _build_content_parts(file, image_url)

    try:
        raw_content = azure_vision_complete(content_parts)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Azure OpenAI error: {e}")

    # Validate with Pydantic
    try:
        report = StrideReport.model_validate_json(raw_content)
    except ValidationError as ve:
        return JSONResponse(status_code=502, content={
            "error": "Validation failed",
            "details": json.loads(ve.json()),
            "raw": raw_content
        })

    # Render Markdown and compute risk summary
    md = to_markdown(report)
    risk = summarize_risk(report)

    if markdown_only:
        return PlainTextResponse(content=md, media_type="text/markdown")

    payload = json.loads(report.model_dump_json(by_alias=True))
    payload["report_markdown"] = md
    payload["risk_summary"] = risk
    return JSONResponse(content=payload)
