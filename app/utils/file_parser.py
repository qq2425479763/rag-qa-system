from pathlib import Path
from pypdf import PdfReader


def parse_file(file_path: str) -> str:
    """根据文件后缀，自动选择 TXT 或 PDF 解析方式，返回文件文本内容"""
    suffix = Path(file_path).suffix.lower()

    if suffix == ".txt":
        return _parse_txt(file_path)
    elif suffix == ".pdf":
        return _parse_pdf(file_path)
    else:
        raise ValueError(f"不支持的文件类型: {suffix}，只支持 .txt 和 .pdf")


def _parse_txt(file_path: str) -> str:
    with open(file_path, encoding="utf-8") as f:
        return f.read()


def _parse_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages)
