from fastapi import FastAPI, UploadFile, File, HTTPException

from celery.result import AsyncResult
from fastapi.staticfiles import StaticFiles
from .worker import celery_app, process_csv_file

app = FastAPI(title="Sentiment Analysis")

app.mount("/output", StaticFiles(directory="output"), name="output")

@app.get("/")
def read_root():
    return {"Status": "OK"}

@app.post("/upload_csv")
async def upload(file: UploadFile = File(...)):
    if file.content_type != "text/csv":
        raise HTTPException(status_code=400, detail="Please upload a CSV file.")

    content = await file.read()
    content_str = content.decode("utf-8")

    original_filename = file.filename
    original_filename = str(original_filename).split(".")[0]

    task = process_csv_file.delay(content_str, original_filename) # type: ignore

    return {"task_id": task.id, "status_url": f"/task-status/{task.id}"}



@app.get("/task-status/{task_id}")
def get_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "status": result.status,
        "result": result.result if result.ready() else None
    }


