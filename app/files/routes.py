"""
File API Routes
"""

from fastapi import APIRouter, Depends, UploadFile, File
from fastapi.responses import FileResponse
from app.files.schemas import FileUploadResponse
from app.files.services import FileService
from app.auth.models import User
from app.common.middleware import get_current_user

router = APIRouter(prefix="/files", tags=["Files"])


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Upload a file
    
    - **file**: File to upload (multipart/form-data)
    
    Allowed file types: jpg, jpeg, png, gif, pdf
    Maximum file size: 5MB
    
    Returns file metadata and download URL.
    """
    file_metadata = await FileService.upload_file(file, str(current_user.id))
    
    return FileUploadResponse(
        id=str(file_metadata.id),
        filename=file_metadata.filename,
        file_size=file_metadata.file_size,
        file_type=file_metadata.file_type,
        created_at=file_metadata.created_at,
        download_url=f"/files/{str(file_metadata.id)}"
    )


@router.get("/{file_id}")
async def download_file(
    file_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Download a file by ID
    
    Returns the actual file content.
    Access control: Only the uploader can download (simplified).
    """
    file_metadata = await FileService.get_file_metadata(file_id, str(current_user.id))
    file_path = FileService.get_file_path(file_metadata)
    
    return FileResponse(
        path=file_path,
        filename=file_metadata.filename,
        media_type=file_metadata.file_type
    )
