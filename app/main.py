from fastapi import FastAPI
from app.routers import documents, qa, auth
from app.models.database import init_db

app = FastAPI(title="AI文档问答系统")

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(qa.router)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def hello():
    return {"message": "Hello World! AI文档问答系统启动成功!"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
