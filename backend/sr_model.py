import cv2
import numpy as np
import torch
from PIL import Image
from realesrgan import RealESRGANer
from basicsr.archs.rrdbnet_arch import RRDBNet

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL: RealESRGANer | None = None

MODEL_PATH = "weights/RealESRGAN_x4plus.pth"


def get_device() -> str:
    return str(DEVICE)


def load_model() -> RealESRGANer:
    global MODEL

    if MODEL is None:
        net = RRDBNet(
            num_in_ch=3,
            num_out_ch=3,
            num_feat=64,
            num_block=23,
            num_grow_ch=32,
            scale=4,
        )

        MODEL = RealESRGANer(
            scale=4,
            model_path=MODEL_PATH,
            model=net,
            tile=0,
            tile_pad=10,
            pre_pad=0,
            half=False,
            device=DEVICE,
        )

    return MODEL


def enhance_image(image: Image.Image) -> Image.Image:
    model = load_model()

    image_np = np.array(image)

    if image_np.ndim == 2:
        image_np = cv2.cvtColor(image_np, cv2.COLOR_GRAY2BGR)
    elif image_np.shape[2] == 4:
        image_np = cv2.cvtColor(image_np, cv2.COLOR_RGBA2BGR)
    else:
        image_np = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)

    output, _ = model.enhance(image_np, outscale=4)

    output_rgb = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)
    return Image.fromarray(output_rgb)