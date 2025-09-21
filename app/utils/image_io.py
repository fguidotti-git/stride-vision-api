import base64
from io import BytesIO
from PIL import Image

def normalize_image_to_png_bytes(raw_bytes: bytes, max_dim: int = 2000) -> bytes:
    """
    Open image bytes, optionally downscale large images, convert to PNG bytes.
    Keeps payload smaller and compatible with vision APIs.
    """
    with Image.open(BytesIO(raw_bytes)) as img:
        ratio = min(max_dim / img.width, max_dim / img.height, 1.0)
        if ratio < 1.0:
            img = img.resize((int(img.width * ratio), int(img.height * ratio)))
        out = BytesIO()
        img.save(out, format="PNG")
        return out.getvalue()

def to_data_uri_png(png_bytes: bytes) -> str:
    """
    Build a data URI for inline PNG accepted by Chat Completions (image_url).
    """
    b64 = base64.b64encode(png_bytes).decode("utf-8")
    return f"data:image/png;base64,{b64}"
