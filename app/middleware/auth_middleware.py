from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.services.auth_service import decode_token

security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    FastAPI 依赖：加到任何需要登录才能访问的接口上。
    验证请求头里的 Bearer Token，返回当前用户名。

    用法：
    @router.get("/protected")
    def protected_route(username: str = Depends(get_current_user)):
        return {"msg": f"你好 {username}"}
    """
    username = decode_token(credentials.credentials)
    if username is None:
        raise HTTPException(401, detail="Token 无效或已过期")
    return username
