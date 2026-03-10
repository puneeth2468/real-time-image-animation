from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
import shutil
import os
import subprocess

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/animate")
async def animate(
    source_image: UploadFile = File(...),
    driving_video: UploadFile = File(...)
):
    os.makedirs("temp", exist_ok=True)

    source_path = os.path.join("temp", "source.png")
    driving_path = os.path.join("temp", "driving.mp4")
    result_path = os.path.join("temp", "result.mp4")

    with open(source_path, "wb") as buffer:
        shutil.copyfileobj(source_image.file, buffer)

    with open(driving_path, "wb") as buffer:
        shutil.copyfileobj(driving_video.file, buffer)

    venv_python = os.path.join("venv", "Scripts", "python.exe")

    process = subprocess.run([
    venv_python,
    "demo.py",
    "--config", "config/vox-256.yaml",
    "--checkpoint", "vox-cpk.pth.tar",
    "--source_image", source_path,
    "--driving_video", driving_path,
    "--result_video", result_path,
    "--relative",
    "--adapt_scale",
    "--cpu"
    ])

    if process.returncode != 0:
        return JSONResponse(
            status_code=500,
            content={"error": "Animation failed. Check backend logs."}
        )

    if not os.path.exists(result_path):
        return JSONResponse(
            status_code=500,
            content={"error": "Result video not created."}
        )

    def iterfile(path):
        with open(path, "rb") as file_like:
            yield from file_like

    return StreamingResponse(
        iterfile(result_path),
        media_type="video/mp4"
    )
    if __name__ == "__main__":
     import uvicorn
     uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)