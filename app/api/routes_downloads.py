from fastapi import APIRouter
from pydantic import BaseModel
import logging
from app.services.sftp_service import sftp_download_all_files
from app.services.ftp_service import ftp_download_all_files

logger = logging.getLogger(__name__)
router = APIRouter()

class SFTPDownloadRequest(BaseModel):
    hostname: str
    port: int
    username: str
    key_file_path: str
    remote_path: str
    local_path: str

class FTPDownloadRequest(BaseModel):
    hostname: str
    port: int
    username: str
    password: str
    remote_path: str
    local_path: str

@router.post("/download/sftp/folder")
def sftp_folder_download(req: SFTPDownloadRequest):
    try:
        server_info = req.model_dump(exclude={"remote_path", "local_path"})
        sftp_download_all_files(req.remote_path, server_info, req.local_path)
        return {"status": "queued_all", "type": "SFTP"}
    except Exception as e:
        logger.error(f"SFTP folder download error: {e}")
        return {"status": "error", "message": str(e)}

@router.post("/download/ftp/folder")
def ftp_folder_download(req: FTPDownloadRequest):
    try:
        server_info = req.model_dump(exclude={"remote_path", "local_path"})
        ftp_download_all_files(req.remote_path, server_info, req.local_path)
        return {"status": "queued_all", "type": "FTP"}
    except Exception as e:
        logger.error(f"FTP folder download error: {e}")
        return {"status": "error", "message": str(e)}