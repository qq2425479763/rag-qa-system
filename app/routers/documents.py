import os
import shutil
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.utils.file_parser import parse_file

router = APIRouter(prefix="/documents", tags=["文档管理"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # 1. 检查文件类型
    suffix = Path(file.filename).suffix.lower()
    if suffix not in (".txt", ".pdf"):
        raise HTTPException(400, detail=f"不支持的文件类型: {suffix}")

    # 2. 保存到本地 uploads/ 目录
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # 3. 解析文件内容
    try:
        text = parse_file(str(file_path))
    except Exception as e:
        os.remove(file_path)
        raise HTTPException(500, detail=f"文件解析失败: {str(e)}")

    # 4. 返回解析结果
    return {
        "filename": file.filename,
        "size": len(content),
        "text_preview": text[:300],  # 前300字预览
        "text_length": len(text),
    }
