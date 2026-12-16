import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class Config:
    """ Define system configs here """

    CAMERA_NAME = os.getenv("CAMERA_NAME") or ""

print(Config.CAMERA_NAME)