# my_tasks

A **FastAPI**-based file downloader that supports downloading all files from **SFTP** and **FTP** servers using **Dramatiq** for asynchronous task management and **Redis** for progress tracking.

---

## Features

- Download all files from a remote **SFTP** folder using private key authentication.
- Download all files from a remote **FTP** folder using username/password authentication.
- Tracks download progress and failed files in **Redis**.
- Asynchronous, concurrent downloads using **Dramatiq**.
- Retry mechanism for failed downloads.
- Simple FastAPI endpoints to queue downloads.

---

## Project Structure


---

## Requirements

- Python 3.12+
- Redis server running on `localhost:63791` (adjustable in `progress_tracker.py`)
- Private key for SFTP authentication (Ed25519)
- Access to FTP server with username/password

Install dependencies:

```bash
pip install -r requirements.txt

Usage

1. Start Redis:

redis-server --port 63791


2. Start Dramatiq worker:

dramatiq app.workers.tasks


3. Start FastAPI server:

uvicorn app.main:app --reload


4. API Endpoints:

SFTP Folder Download

POST /download/sftp/folder
Content-Type: application/json

{
    "hostname": "sftp.example.com",
    "port": 22,
    "username": "user",
    "key_file_path": "tmp/keys/id_ed25519",
    "remote_path": "/remote/folder",
    "local_path": "tmp/downloads"
}


FTP Folder Download

POST /download/ftp/folder
Content-Type: application/json

{
    "hostname": "ftp.example.com",
    "port": 21,
    "username": "user",
    "password": "pass",
    "remote_path": "/remote/folder",
    "local_path": "tmp/downloads"
}
