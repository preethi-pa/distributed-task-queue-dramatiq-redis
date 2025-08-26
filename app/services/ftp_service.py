import os
import logging
from ftplib import FTP
from app.workers.tasks import download_ftp_file_task
from app.utils.progress_tracker import init_progress

logger = logging.getLogger(__name__)

def ftp_download_all_files(remote_path, server_info, local_path):
    ftp = FTP()
    try:
        ftp.connect(server_info["hostname"], server_info["port"])
        ftp.login(server_info["username"], server_info["password"])
        logger.info(f"Connected to FTP {server_info['hostname']}:{server_info['port']}")

        os.makedirs(local_path, exist_ok=True)

        files = ftp.nlst(remote_path)  # get list of file names
        init_progress(len(files))      # initialize progress tracking
        logger.info(f"Found {len(files)} files in {remote_path}")

        # enqueue download tasks
        list(map(
            lambda f: download_ftp_file_task.send(remote_path, os.path.basename(f), server_info, local_path),
            files
        ))
        logger.info(f"Queued {len(files)} files for download from {remote_path}")

    except Exception as e:
        logger.error(f"FTP list/download scheduling failed: {e}", exc_info=True)
        raise
    finally:
        ftp.quit()
        logger.info(f"FTP connection closed for {server_info['hostname']}")
