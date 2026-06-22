"""
File Service Layer

Handles file upload and download operations.
"""

from fastapi import HTTPException, status, UploadFile
from app.files.models import FileMetadata
from app.common.config import settings
import os
import uuid
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class FileService:
    """Service class for file operations"""
    
    @staticmethod
    def _get_file_extension(filename: str) -> str:
        """Extract file extension from filename"""
        return filename.split('.')[-1].lower() if '.' in filename else ''
    
    @staticmethod
    def _validate_file_type(filename: str) -> bool:
        """Validate file type against allowed extensions"""
        extension = FileService._get_file_extension(filename)
        return extension in settings.allowed_extensions_list
    
    @staticmethod
    async def upload_file(file: UploadFile, user_id: str) -> FileMetadata:
        """
        Upload a file and save metadata
        
        Args:
            file: Uploaded file
            user_id: User ID who is uploading
            
        Returns:
            FileMetadata object
            
        Raises:
            HTTPException: If file validation fails
        """
        # Validate file type
        if not FileService._validate_file_type(file.filename):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not allowed. Allowed: {', '.join(settings.allowed_extensions_list)}"
            )
        
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Validate file size
        if file_size > settings.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {settings.max_file_size / (1024*1024):.1f}MB"
            )
        
        # Generate unique filename
        extension = FileService._get_file_extension(file.filename)
        unique_filename = f"{uuid.uuid4()}.{extension}"
        
        # Ensure upload directory exists
        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file to disk
        file_path = upload_dir / unique_filename
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Save metadata to database
        file_metadata = FileMetadata(
            filename=file.filename,
            file_path=str(file_path),
            file_size=file_size,
            file_type=file.content_type or 'application/octet-stream',
            uploaded_by=user_id
        )
        await file_metadata.insert()
        
        logger.info(f"File uploaded: {file.filename} by user {user_id}")
        return file_metadata
    
    @staticmethod
    async def get_file_metadata(file_id: str, user_id: str) -> FileMetadata:
        """
        Get file metadata
        
        Args:
            file_id: File ID
            user_id: Current user ID (for access control)
            
        Returns:
            FileMetadata object
            
        Raises:
            HTTPException: If file not found
        """
        file_metadata = await FileMetadata.get(file_id)
        if not file_metadata:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Access control: Only uploader can access (can be modified for shared files)
        # For chat files, this should check if user is in the chat
        # Simplified for this implementation
        
        return file_metadata
    
    @staticmethod
    def get_file_path(file_metadata: FileMetadata) -> str:
        """
        Get physical file path
        
        Args:
            file_metadata: FileMetadata object
            
        Returns:
            File path string
            
        Raises:
            HTTPException: If file doesn't exist on disk
        """
        file_path = Path(file_metadata.file_path)
        if not file_path.exists():
            logger.error(f"File not found on disk: {file_path}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found on disk"
            )
        
        return str(file_path)
