"""UI-specific API endpoints for the React frontend."""

import logging
import aiofiles
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from injector import inject, singleton
from pydantic import BaseModel

from smarty_doc.server.ingest.ingest_service import IngestService
from smarty_doc.settings.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1/ui", tags=["ui"])


class IngestedFileResponse(BaseModel):
    doc_id: str
    doc_metadata: Dict[str, Any]


class SettingsResponse(BaseModel):
    ui: Dict[str, Any]
    llm: Dict[str, Any]
    embedding: Dict[str, Any]


@singleton
class UIService:
    @inject
    def __init__(self, ingest_service: IngestService) -> None:
        self._ingest_service = ingest_service

    def get_ingested_files(self) -> List[IngestedFileResponse]:
        """Get list of ingested files."""
        files = []
        for ingested_document in self._ingest_service.list_ingested():
            if ingested_document.doc_metadata is None:
                continue
            files.append(
                IngestedFileResponse(
                    doc_id=ingested_document.doc_id,
                    doc_metadata=ingested_document.doc_metadata
                )
            )
        return files

    def get_settings(self) -> SettingsResponse:
        """Get current settings."""
        current_settings = settings()
        return SettingsResponse(
            ui={
                "enabled": current_settings.ui.enabled,
                "path": current_settings.ui.path,
                "default_mode": current_settings.ui.default_mode,
                "default_chat_system_prompt": current_settings.ui.default_chat_system_prompt,
                "default_query_system_prompt": current_settings.ui.default_query_system_prompt,
                "default_summarization_system_prompt": current_settings.ui.default_summarization_system_prompt,
                "delete_file_button_enabled": current_settings.ui.delete_file_button_enabled,
                "delete_all_files_button_enabled": current_settings.ui.delete_all_files_button_enabled,
            },
            llm={
                "mode": current_settings.llm.mode,
                "max_new_tokens": current_settings.llm.max_new_tokens,
                "context_window": current_settings.llm.context_window,
                "temperature": current_settings.llm.temperature,
                "prompt_style": current_settings.llm.prompt_style,
            },
            embedding={
                "mode": current_settings.embedding.mode,
                "embed_dim": current_settings.embedding.embed_dim,
            }
        )


def get_ui_service() -> UIService:
    """Dependency to get UIService instance."""
    from smarty_doc.di import global_injector
    return global_injector.get(UIService)


def get_ingest_service() -> IngestService:
    """Dependency to get IngestService instance."""
    from smarty_doc.di import global_injector
    return global_injector.get(IngestService)


@router.get("/files", response_model=List[IngestedFileResponse])
async def get_ingested_files(ui_service: UIService = Depends(get_ui_service)):
    """Get list of ingested files."""
    try:
        return ui_service.get_ingested_files()
    except Exception as e:
        logger.error(f"Error getting ingested files: {e}")
        raise HTTPException(status_code=500, detail="Failed to get ingested files")


@router.get("/settings", response_model=SettingsResponse)
async def get_settings(ui_service: UIService = Depends(get_ui_service)):
    """Get current settings."""
    try:
        return ui_service.get_settings()
    except Exception as e:
        logger.error(f"Error getting settings: {e}")
        raise HTTPException(status_code=500, detail="Failed to get settings")


@router.post("/upload")
async def upload_files(
    files: List[UploadFile] = File(...),
    ingest_service: IngestService = Depends(get_ingest_service)
):
    """Upload files for ingestion."""
    try:
        file_paths = []
        for file in files:
            # Save uploaded file temporarily
            file_path = f"/tmp/{file.filename}"
            content = await file.read()
            async with aiofiles.open(file_path, "wb") as buffer:
                await buffer.write(content)
            file_paths.append(file_path)

        # Ingest the files
        ingest_service.bulk_ingest([
            (file.filename, file_path) for file, file_path in zip(files, file_paths)
        ])

        return {"message": f"Successfully uploaded {len(files)} files"}
    except Exception as e:
        logger.error(f"Error uploading files: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload files")


@router.delete("/files/{file_name}")
async def delete_file(
    file_name: str,
    ingest_service: IngestService = Depends(get_ingest_service)
):
    """Delete a specific file."""
    try:
        # Find and delete all documents with this file name
        deleted_count = 0
        for ingested_document in ingest_service.list_ingested():
            if (
                ingested_document.doc_metadata
                and ingested_document.doc_metadata.get("file_name") == file_name
            ):
                ingest_service.delete(ingested_document.doc_id)
                deleted_count += 1

        if deleted_count == 0:
            raise HTTPException(status_code=404, detail="File not found")

        return {"message": f"Successfully deleted {deleted_count} documents for file {file_name}"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file {file_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete file")


@router.delete("/files")
async def delete_all_files(
    ingest_service: IngestService = Depends(get_ingest_service)
):
    """Delete all ingested files."""
    try:
        ingested_files = ingest_service.list_ingested()
        deleted_count = len(ingested_files)
        
        for ingested_document in ingested_files:
            ingest_service.delete(ingested_document.doc_id)

        return {"message": f"Successfully deleted {deleted_count} files"}
    except Exception as e:
        logger.error(f"Error deleting all files: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete all files")
