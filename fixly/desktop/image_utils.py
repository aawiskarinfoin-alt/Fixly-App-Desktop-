from pathlib import Path
from PIL import Image, ImageOps
import uuid

PHOTOS_DIR = Path(__file__).resolve().parent / "assets" / "worker_photos"
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)


def process_and_save_photo(source_path: str, size=(300, 300)) -> str:
    """Validates, center-crops, resizes, and saves a worker profile photo."""
    with Image.open(source_path) as img:
        img = img.convert("RGB")
        img = ImageOps.fit(img, size, method=Image.Resampling.LANCZOS)
        filename = f"worker_{uuid.uuid4().hex[:10]}.jpg"
        dest_path = PHOTOS_DIR / filename
        img.save(dest_path, format="JPEG", quality=88)
        return str(dest_path)
