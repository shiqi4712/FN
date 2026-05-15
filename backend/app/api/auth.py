from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import verify_password, create_access_token
from app.dependencies import get_db, get_current_user
from app.models.admin import Admin
from app.models.teacher import Teacher

router = APIRouter()


@router.post("/login")
def login(payload: dict, db: Session = Depends(get_db)):
    username = payload.get("username", "")
    password = payload.get("password", "")

    user = db.query(Admin).filter(Admin.username == username, Admin.is_active == True).first()
    if user and verify_password(password, user.password_hash):
        token = create_access_token(user.id)
        return {"code": 0, "data": {"access_token": token, "token_type": "bearer", "user": {"id": user.id, "name": user.name, "role": user.role.value}}, "message": "ok"}

    user = db.query(Teacher).filter(Teacher.username == username, Teacher.is_active == True).first()
    if user and verify_password(password, user.password_hash):
        token = create_access_token(user.id)
        return {"code": 0, "data": {"access_token": token, "token_type": "bearer", "user": {"id": user.id, "name": user.name, "role": user.role.value}}, "message": "ok"}

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")


@router.get("/me")
def get_me(user=Depends(get_current_user)):
    return {
        "code": 0,
        "data": {
            "id": user.id,
            "name": user.name,
            "role": user.role.value if hasattr(user.role, "value") else user.role,
            "campus": getattr(user, "campus", ""),
        },
        "message": "ok",
    }
