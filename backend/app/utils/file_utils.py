import hashlib
import os
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from app.config import settings

ALLOWED_EXTENSIONS = {
    "image": {".jpg", ".jpeg", ".png", ".webp", ".tiff", ".tif"},
    "audio": {".wav", ".mp3", ".flac", ".m4a", ".ogg"},
    "video": {".mp4", ".avi", ".mov", ".mkv", ".webm"},
}

def validate_file_extension(filename: str, category: str) -> str:
    ext = Path(filename).suffix.lower()
    allowed = ALLOWED_EXTENSIONS.get(category, set())
    if ext not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "INVALID_FILE",
                "message": f"Unsupported extension '{ext}' for {category} analysis. Allowed: {', '.join(sorted(allowed))}"
            }
        )
    return ext

async def save_temp_file(file: UploadFile, category: str) -> tuple[Path, str, int]:
    ext = validate_file_extension(file.filename or "file", category)
    
    file_id = uuid.uuid4().hex
    temp_filename = f"{category}_{file_id}{ext}"
    temp_path = settings.UPLOAD_DIR / temp_filename
    
    sha256_hash = hashlib.sha256()
    size = 0
    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    
    try:
        with open(temp_path, "wb") as f:
            while chunk := await file.read(8192):
                size += len(chunk)
                if size > max_bytes:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail={
                            "code": "FILE_TOO_LARGE",
                            "message": f"File size exceeds maximum allowed limit of {settings.MAX_FILE_SIZE_MB}MB."
                        }
                    )
                f.write(chunk)
                sha256_hash.update(chunk)
    except Exception as e:
        if temp_path.exists():
            temp_path.unlink()
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "PROCESSING_ERROR",
                "message": f"Error saving upload: {str(e)}"
            }
        )
        
    return temp_path, f"sha256:{sha256_hash.hexdigest()}", size

def cleanup_temp_file(file_path: Path):
    try:
        if file_path and file_path.exists():
            file_path.unlink()
    except Exception:
        pass
