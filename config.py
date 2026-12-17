import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class Config:
    """ Define system configs here """

    CAMERA_NAME = os.getenv("CAMERA_NAME") or ""
    
    QR_OUTLINE_COLOR = os.getenv("QR_OUTLINE_COLOR") or (42, 154, 207)
    QR_OUTLINE_THICKNESS = os.getenv("QR_OUTLINE_THICKNESS") or 2

    QR_TEXT_COLOR = os.getenv("QR_TEXT_COLOR") or (42, 154, 207)
    QR_TEXT_THICKNESS = os.getenv("QR_TEXT_THICKNESS") or 3
    QR_TEXT_FONT_SCALE = os.getenv("QR_TEXT_FONT_SCALE") or 0.6


print(Config.QR_OUTLINE_COLOR)