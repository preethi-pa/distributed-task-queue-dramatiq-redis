import time
import redis
import logging

logger = logging.getLogger(__name__)

r = redis.Redis(host="localhost", port=63791, db=0)  # adjust if needed

def init_progress(total_files: int):
    """Initialize tracking keys in Redis"""
    r.set("download_start_time", time.time())
    r.set("download_counter", 0)
    r.set("download_total", total_files)
    r.delete("failed_files")  # reset failed file list
    logger.info(f"Progress initialized for {total_files} files")

def mark_file_done(filename: str = None, success: bool = True):
    """Increment counter and track failed files"""
    if not success and filename:
        r.rpush("failed_files", filename)

    completed = r.incr("download_counter")
    total = int(r.get("download_total"))

    if completed == total:
        start = float(r.get("download_start_time"))
        end = time.time()
        failed = r.lrange("failed_files", 0, -1)
        failed = [f.decode() for f in failed]

        logger.info(f"Total download time: {end - start:.2f} seconds for {total} files")
        logger.info(f"Successfully downloaded: {total - len(failed)} files")
        logger.info(f"Failed downloads: {len(failed)} files: {failed}")

        # cleanup
        r.delete("download_start_time", "download_counter", "download_total", "failed_files")
