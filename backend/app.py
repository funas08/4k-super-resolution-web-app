import io
import os
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .image_utils import finalize_4k, image_to_bytes, is_aspect_ratio_16_9, load_image_from_upload
from .sr_model import enhance_image

app = FastAPI(title="4K Super-Resolution API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def read_root():
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Frontend is not built. Run the React dev server or build the frontend."}


@app.post("/api/upscale")
async def upscale_image(file: UploadFile = File(...), output_format: str = "png"):
    if file.content_type not in {"image/png", "image/jpeg", "image/jpg"}:
        raise HTTPException(status_code=415, detail="Only PNG and JPEG images are supported.")

    try:
        image = await load_image_from_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=415, detail=str(exc))

    if not is_aspect_ratio_16_9(image):
        raise HTTPException(status_code=400, detail="Uploaded image must have a 16:9 aspect ratio.")

    try:
        sr_image = enhance_image(image)
        output_image = finalize_4k(sr_image)
    # except Exception as exc:
    #     raise HTTPException(status_code=500, detail=f"Super-resolution failed: {exc}")
    except Exception as exc:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Super-resolution failed: {exc}")

    output_format = output_format.lower()
    if output_format not in {"png", "jpeg"}:
        output_format = "png"

    image_bytes = image_to_bytes(output_image, output_format)
    media_type = "image/jpeg" if output_format == "jpeg" else "image/png"
    filename = f"superres.{output_format}"

    return StreamingResponse(
        io.BytesIO(image_bytes),
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
