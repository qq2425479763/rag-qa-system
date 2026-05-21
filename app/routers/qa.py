from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.rag_service import process_document, ask_question, get_document_list

router = APIRouter(prefix="/qa", tags=["智能问答"])


class ProcessRequest(BaseModel):
    filename: str = Field(..., description="已上传的文件名")


class AskRequest(BaseModel):
    filename: str = Field(..., description="要提问的文档名")
    question: str = Field(..., description="你想问的问题")


@router.post("/process")
def process(req: ProcessRequest):
    """将已上传的文件向量化并存入 ChromaDB（上传后必须调用此接口才能提问）"""
    from pathlib import Path
    file_path = Path("uploads") / req.filename
    if not file_path.exists():
        raise HTTPException(404, detail=f"文件 {req.filename} 不存在，请先上传")

    try:
        result = process_document(str(file_path), req.filename)
    except Exception as e:
        raise HTTPException(500, detail=f"文档处理失败: {str(e)}")

    return result


@router.post("/ask")
def ask(req: AskRequest):
    """对已处理的文档提问"""
    result = ask_question(req.question, req.filename)
    if "error" in result:
        raise HTTPException(400, detail=result["error"])
    return result


@router.get("/documents")
def list_documents():
    """列出已存储的所有文档"""
    return {"documents": get_document_list()}
