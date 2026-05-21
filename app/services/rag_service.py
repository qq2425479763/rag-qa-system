import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from chromadb import PersistentClient
from chromadb.utils import embedding_functions
from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, CHROMA_PERSIST_DIR

# 向量模型：把文字变成数字向量（免费，本地运行，支持中文）
# 第一次运行会自动下载模型（约 120MB），之后直接用
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)

# ChromaDB 客户端
chroma_client = PersistentClient(path=CHROMA_PERSIST_DIR)

# 文档切分器：把长文档切成小块，每块 500 字，块之间重叠 50 字
# 重叠是为了避免一句话被切在两块的边界上
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""],
)


def process_document(file_path: str, filename: str) -> dict:
    """处理文档：读取 → 切块 → 向量化 → 存入 ChromaDB"""
    # 读取文件
    from app.utils.file_parser import parse_file
    text = parse_file(file_path)

    # 切分成小块
    chunks = text_splitter.split_text(text)
    if not chunks:
        return {"error": "文档内容为空"}

    # 为每个块生成唯一 ID
    chunk_ids = [f"{filename}_chunk_{i}" for i in range(len(chunks))]

    # 存入 ChromaDB（用文件名当集合名）
    collection_name = _safe_collection_name(filename)
    collection = chroma_client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_fn,
    )

    # 如果已有同名文档数据，先清掉
    existing = collection.get()
    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    collection.add(
        ids=chunk_ids,
        documents=chunks,
    )

    return {
        "filename": filename,
        "chunks": len(chunks),
        "collection": collection_name,
    }


def ask_question(question: str, filename: str) -> dict:
    """根据文档内容回答问题"""
    collection_name = _safe_collection_name(filename)

    try:
        collection = chroma_client.get_collection(
            name=collection_name,
            embedding_function=embedding_fn,
        )
    except Exception:
        return {"error": f"未找到文档 '{filename}'，请先上传并处理该文档"}

    # 1. 检索：从 ChromaDB 中搜出最相关的 3 个文本块
    results = collection.query(
        query_texts=[question],
        n_results=3,
    )

    retrieved_chunks = results["documents"][0]  # 第一个查询的结果

    if not retrieved_chunks:
        return {"answer": "未找到相关内容，请确认文档中是否包含相关信息。", "sources": []}

    # 2. 增强：把搜到的内容拼成"参考资料"
    context = "\n\n---\n\n".join(retrieved_chunks)

    # 3. 生成：让 DeepSeek 根据参考资料回答问题
    llm = ChatOpenAI(
        model=DEEPSEEK_MODEL,
        base_url=DEEPSEEK_BASE_URL,
        api_key=DEEPSEEK_API_KEY,
        temperature=0.3,  # 降低温度让回答更精确
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", """你是一个文档问答助手。请根据以下参考资料回答问题。
如果参考资料中没有相关信息，请直接说"该文档中未提及此内容"，不要编造答案。
回答时请用中文，简洁准确。"""),
        ("human", """参考资料：
{context}

问题：{question}"""),
    ])

    chain = prompt | llm | StrOutputParser()
    answer = chain.invoke({"context": context, "question": question})

    return {
        "answer": answer,
        "sources": retrieved_chunks,
    }


def get_document_list() -> list:
    """列出 ChromaDB 中已存储的所有文档集合"""
    collections = chroma_client.list_collections()
    return [c.name for c in collections]


def _safe_collection_name(filename: str) -> str:
    """把文件名转成 ChromaDB 允许的集合名（只保留字母数字下划线）"""
    import re
    name = os.path.splitext(filename)[0]
    name = re.sub(r"[^a-zA-Z0-9_一-鿿]", "_", name)
    return name[:63]  # ChromaDB 集合名最长 63 字符
