from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.models.user import User
from app.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """明文密码 → bcrypt 哈希（不可逆，数据库泄露时密码也不被盗）"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证用户输入的明文密码是否跟数据库里的哈希匹配"""
    return pwd_context.verify(plain_password, hashed_password)


def create_token(username: str) -> str:
    """生成 JWT Token（加密字符串，里面夹了用户名和过期时间）"""
    expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    payload = {"sub": username, "exp": expire}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> str | None:
    """解析 JWT Token，拿出里面的用户名；过期或伪造的返回 None"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None


def register_user(db: Session, username: str, email: str, password: str) -> dict:
    """注册新用户"""
    # 查用户名是否已被占用
    if db.query(User).filter(User.username == username).first():
        return {"error": "用户名已存在"}
    if db.query(User).filter(User.email == email).first():
        return {"error": "邮箱已被注册"}

    user = User(
        username=username,
        email=email,
        hashed_password=hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_token(username)
    return {"username": username, "token": token, "message": "注册成功"}


def login_user(db: Session, username: str, password: str) -> dict:
    """用户登录"""
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return {"error": "用户名或密码错误"}
    if not verify_password(password, user.hashed_password):
        return {"error": "用户名或密码错误"}

    token = create_token(username)
    return {"username": username, "token": token, "message": "登录成功"}
