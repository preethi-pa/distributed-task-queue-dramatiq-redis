import dramatiq
import logging
import paramiko
from ftplib import FTP
import os
from app.utils.progress_tracker import mark_file_done

logger = logging.getLogger(__name__)

@dramatiq.actor(max_retries=3, min_backoff=10000)
def download_sftp_file_task(remote_path, filename, server_info, local_path):
    transport = None
    try:

        key = paramiko.Ed25519Key.from_private_key_file(server_info["key_file_path"])
        transport = paramiko.Transport((server_info["hostname"], server_info["port"]))
        transport.connect(username=server_info["username"], pkey=key)
        sftp = paramiko.SFTPClient.from_transport(transport)

        remote_file = os.path.join(remote_path, filename)
        local_file = os.path.join(local_path, filename)
        sftp.get(remote_file, local_file)
        logger.info(f"Downloaded SFTP file: {remote_file} → {local_file}")

        # mark progress in Redis
        mark_file_done(success=True, filename=filename)

    except Exception as e:
        logger.warning(f"Retry downloading {filename} due to error: {e}")
        mark_file_done(success=False, filename=filename)
        # logger.error(f"SFTP download failed for {filename}: {e}", exc_info=True)
        raise
    finally:
        transport.close()

@dramatiq.actor(max_retries=3, min_backoff=1000, max_backoff=10000)
def download_ftp_file_task(remote_path, filename, server_info, local_path):
    try:
        ftp = FTP()
        ftp.connect(server_info["hostname"], server_info["port"])
        ftp.login(server_info["username"], server_info["password"])

        os.makedirs(local_path, exist_ok=True)

        remote_file = f"{remote_path}/{filename}"   # build full remote path
        local_file = os.path.join(local_path, filename)

        with open(local_file, "wb") as f:
            ftp.retrbinary(f"RETR {remote_file}", f.write)

        logger.info(f"Downloaded FTP file: {remote_file} → {local_file}")

        # Track progress in Redis
        mark_file_done(filename, success=True)

    except Exception as e:
        # print(f"FTP download failed for {filename}: {e}")
        logger.warning(f"Retrying FTP download for {filename}: {e}", exc_info=True)
        mark_file_done(filename, success=False)
        raise  # Dramatiq will retry
    finally:
        ftp.quit()
