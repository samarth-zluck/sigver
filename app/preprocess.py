import io
import torch
from skimage.io import imread
from skimage import img_as_ubyte
from sigver.preprocessing.normalize import preprocess_signature
import numpy as np

CANVAS_SIZE = (952, 1360)

def preprocess_from_bytes(file_bytes: bytes):
    image = img_as_ubyte(
        imread(io.BytesIO(file_bytes), as_gray=True)
    )

    processed = preprocess_signature(image, CANVAS_SIZE)

    tensor = (
        torch.from_numpy(processed)
        .view(1, 1, 150, 220)
        .float()
        .div(255.0)
    )
    return [tensor]