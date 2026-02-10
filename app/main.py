import time
from fastapi import FastAPI, UploadFile
from fastapi.responses import JSONResponse
from app.rag import ingest, ask, extract

app = FastAPI()


@app.get("/")
def home():
    return {"status": "running"}


# ---------- UPLOAD ----------
@app.post("/upload")
async def upload(file: UploadFile):

    try:
        content = await file.read()

        result = ingest(content)   # <- already returns dict

        return JSONResponse(content=result)

    except Exception as e:
        print("UPLOAD ERROR:", str(e))
        return JSONResponse(
            content={"error": str(e)},
            status_code=500
        )


# ---------- ASK ----------
@app.post("/ask")
async def q(q: str):

    try:
        return JSONResponse(content=ask(q))

    except Exception as e:
        print("ASK ERROR:", str(e))
        return JSONResponse(
            content={"error": str(e)},
            status_code=500
        )


# ---------- EXTRACT ----------
@app.post("/extract")
async def e():

    try:
        return JSONResponse(content=extract())

    except Exception as e:
        print("EXTRACT ERROR:", str(e))
        return JSONResponse(
            content={"error": str(e)},
            status_code=500
        )
