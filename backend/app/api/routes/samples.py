import json
import os
import mimetypes
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.config import settings
from app.core.logging import logger

router = APIRouter(prefix="/demo-samples", tags=["Demo Samples"])

# Locate demo_samples directory across candidate root paths
def _find_demo_samples_dir() -> Path:
    from app.config import BACKEND_DIR, PROJECT_ROOT
    candidate_paths = [
        PROJECT_ROOT / "demo_samples",
        BACKEND_DIR.parent / "demo_samples",
        BACKEND_DIR / "demo_samples",
        Path("demo_samples").resolve(),
    ]
    for p in candidate_paths:
        if p.exists() and p.is_dir():
            return p
    default_path = PROJECT_ROOT / "demo_samples"
    default_path.mkdir(parents=True, exist_ok=True)
    return default_path

DEMO_SAMPLES_DIR = _find_demo_samples_dir()

class DemoSampleMeta(BaseModel):
    id: str
    modality: str # 'image', 'images', 'audio', 'video', 'text'
    label: str    # 'real', 'fake'
    filename: str
    title: Optional[str] = None
    description: Optional[str] = None
    available: bool = True

@router.get("/metadata", response_model=List[DemoSampleMeta], summary="List Demo Sample Metadata")
async def get_demo_samples_metadata():
    metadata_file = DEMO_SAMPLES_DIR / "metadata.json"
    if not metadata_file.exists():
        logger.warning(f"[DEMO_SAMPLES] metadata.json not found at {metadata_file}")
        return []

    try:
        with open(metadata_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"[DEMO_SAMPLES] Failed to read metadata.json: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to load demo sample library metadata."
        )

    results = []
    for item in data:
        modality = item.get("modality", "")
        # Normalize modality folder name
        folder_mod = "images" if modality in ["image", "images"] else modality
        label = item.get("label", "real")
        filename = item.get("filename", "")
        
        file_path = DEMO_SAMPLES_DIR / folder_mod / label / filename
        is_available = file_path.exists() and file_path.is_file()

        results.append(DemoSampleMeta(
            id=item.get("id", f"{modality}_{label}_{filename}"),
            modality=modality,
            label=label,
            filename=filename,
            title=item.get("title", filename),
            description=item.get("description", ""),
            available=is_available
        ))

    return results

@router.get("/file/{modality}/{label}/{filename}", summary="Download / Stream Demo Sample File")
async def get_demo_sample_file(modality: str, label: str, filename: str):
    # Normalize modality folder name
    folder_mod = "images" if modality in ["image", "images"] else modality
    
    # Path security check: Prevent directory traversal
    if ".." in folder_mod or ".." in label or ".." in filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid sample path.")

    file_path = DEMO_SAMPLES_DIR / folder_mod / label / filename
    if not file_path.exists() or not file_path.is_file():
        logger.warning(f"[DEMO_SAMPLES] Requested sample not found: {file_path}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "SAMPLE_NOT_FOUND", "message": "Demo sample not available."}
        )

    mime_type, _ = mimetypes.guess_type(str(file_path))
    if not mime_type:
        if filename.endswith(".txt"):
            mime_type = "text/plain; charset=utf-8"
        elif filename.endswith(".wav"):
            mime_type = "audio/wav"
        elif filename.endswith(".mp3"):
            mime_type = "audio/mpeg"
        elif filename.endswith(".mp4"):
            mime_type = "video/mp4"
        elif filename.endswith(".png"):
            mime_type = "image/png"
        elif filename.endswith(".jpg") or filename.endswith(".jpeg"):
            mime_type = "image/jpeg"
        else:
            mime_type = "application/octet-stream"

    return FileResponse(
        path=file_path,
        media_type=mime_type,
        filename=filename
    )
