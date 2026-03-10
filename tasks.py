from celery import Celery
import uuid, os
from upscale import upscale

celery = Celery('tasks', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0')

UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

@celery.task
def upscale_task(input_path: str) -> str:
    filename = f"{uuid.uuid4()}.png"
    output_path = os.path.join(PROCESSED_FOLDER, filename)
    upscale(input_path, output_path)
    return filename