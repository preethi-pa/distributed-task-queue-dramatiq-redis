import logging
import paramiko
import os
import stat, posixpath
from app.workers.tasks import download_sftp_file_task
from app.utils.progress_tracker import init_progress

logger = logging.getLogger(__name__)

def sftp_download_all_files(remote_path, server_info, local_path):
    key = paramiko.Ed25519Key.from_private_key_file(server_info["key_file_path"])

    transport = paramiko.Transport((server_info["hostname"], server_info["port"]))
    try:
        transport.connect(username=server_info["username"], pkey=key)
        sftp = paramiko.SFTPClient.from_transport(transport)
        os.makedirs(local_path, exist_ok=True)
        files = sftp.listdir(remote_path)
        file_paths = [f for f in files if not stat.S_ISDIR(sftp.stat(posixpath.join(remote_path, f)).st_mode)]

        init_progress(len(file_paths))
        
        list(map(lambda f: download_sftp_file_task.send(remote_path, f, server_info, local_path), file_paths))
        logger.info(f"Queued {len(file_paths)} files for download from {remote_path}")
        
    except Exception as e:
        logger.error(f"SFTP download failed from {remote_path}: {e}", exc_info=True)
    finally:
        transport.close()
