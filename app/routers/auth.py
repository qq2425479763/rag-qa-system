from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from app.models.database import get_db
from app.services.auth_service import register_user, login_user

router = APIRouter(prefix="/auth", tags=["用户认证"])


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., max_length=100)
    password: str = Field(..., min_length=6, max_length=100)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)


@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    result = register_user(db, req.username, req.email, req.password)
    if "error" in result:
        from fastapi import HTTPException
        raise HTTPException(400, detail=result["error"])
    return result


@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    result = login_user(db, req.username, req.password)
    if "error" in result:
        from fastapi import HTTPException
        raise HTTPException(401, detail=result["error"])
    return result
