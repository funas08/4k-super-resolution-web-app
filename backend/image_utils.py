import io
from typing import Literal
from fastapi import UploadFile
from PIL import Image

OutputFormat = Literal["png", "jpeg"]


async def load_image_from_upload(upload_file: UploadFile) -> Image.Image:
    try:
        contents = await upload_file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        return image
    except Exception as exc:
        raise ValueError("Unable to read uploaded image. Please provide a valid PNG or JPEG file.") from exc


def is_aspect_ratio_16_9(image: Image.Image) -> bool:
    width, height = image.size
    if height == 0:
        return False
    ratio = width / height
    return abs(ratio - 16 / 9) < 0.01


def finalize_4k(image: Image.Image) -> Image.Image:
    return image.resize((3840, 2160), Image.LANCZOS)


def image_to_bytes(image: Image.Image, output_format: OutputFormat) -> bytes:
    output = io.BytesIO()
    save_format = "JPEG" if output_format == "jpeg" else "PNG"
    save_kwargs = {"quality": 95, "optimize": True} if save_format == "JPEG" else {"optimize": True}
    image.save(output, format=save_format, **save_kwargs)
    return output.getvalue()
