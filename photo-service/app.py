from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from PIL import Image
import os

app = FastAPI()

PHOTO_ROOT = Path("/photos")
THUMB_ROOT = PHOTO_ROOT / ".thumbs"
THUMB_ROOT.mkdir(parents=True, exist_ok=True)

THUMB_SIZE = (300, 300)


# -----------------------------
# Helper: generate thumbnail
# -----------------------------
def get_thumbnail(camera_id: str, filename: str) -> Path:
    src = PHOTO_ROOT / camera_id / filename
    if not src.exists():
        raise HTTPException(status_code=404, detail="Image not found")

    thumb_dir = THUMB_ROOT / camera_id
    thumb_dir.mkdir(parents=True, exist_ok=True)

    thumb_path = thumb_dir / filename

    if not thumb_path.exists():
        try:
            img = Image.open(src)
            img.thumbnail(THUMB_SIZE)
            img.save(thumb_path)
        except Exception:
            raise HTTPException(status_code=500, detail="Thumbnail generation failed")

    return thumb_path


# -----------------------------
# HTML helpers
# -----------------------------
def html_page(title: str, body: str) -> HTMLResponse:
    return HTMLResponse(f"""
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; }}
            .thumb {{ margin: 10px; display: inline-block; }}
            img {{ border: 1px solid #ccc; }}
            a {{ text-decoration: none; color: #333; }}
        </style>
    </head>
    <body>
        <h1>{title}</h1>
        {body}
    </body>
    </html>
    """)


# -----------------------------
# Routes
# -----------------------------

@app.get("/", response_class=HTMLResponse)
def list_cameras():
    cameras = [d.name for d in PHOTO_ROOT.iterdir() if d.is_dir() and d.name != ".thumbs"]

    body = "<ul>"
    for cam in cameras:
        body += f'<li><a href="/camera/{cam}">{cam}</a></li>'
    body += "</ul>"

    return html_page("Cameras", body)


@app.get("/camera/{camera_id}", response_class=HTMLResponse)
def list_photos(camera_id: str):
    cam_dir = PHOTO_ROOT / camera_id
    if not cam_dir.exists():
        raise HTTPException(status_code=404, detail="Camera not found")

    images = sorted([f.name for f in cam_dir.iterdir() if f.suffix.lower() == ".jpg"])

    body = ""
    for img in images:
        body += f"""
        <div class="thumb">
            <a href="/image/{camera_id}/{img}">
                <img src="/thumb/{camera_id}/{img}" width="300">
            </a>
        </div>
        """

    return html_page(f"Photos from {camera_id}", body)


@app.get("/image/{camera_id}/{filename}")
def full_image(camera_id: str, filename: str):
    path = PHOTO_ROOT / camera_id / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(path)


@app.get("/thumb/{camera_id}/{filename}")
def thumbnail(camera_id: str, filename: str):
    thumb_path = get_thumbnail(camera_id, filename)
    return FileResponse(thumb_path)