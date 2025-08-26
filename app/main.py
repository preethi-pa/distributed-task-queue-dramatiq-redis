from fastapi import FastAPI
from app.api.routes_downloads import router
from app.utils.logging_config import setup_logging

setup_logging()

app = FastAPI()
app.include_router(router)

@app.get("/")
def root():
    return {"message": "FastAPI + Dramatiq + Redis SFTP/FTP Downloader"}