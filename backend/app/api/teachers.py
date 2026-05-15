from typing import Optional
import io
import csv
import pandas as pd
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.security import get_password_hash
from app.dependencies import get_db, get_current_admin
from app.models.teacher import Teacher
from app.models.enums import TeacherRole

router = APIRouter()


@router.get("")
def list_teachers(
    page: int = 1,
    size: int = 20,
    campus: Optional[str] = None,
    group_name: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    query = db.query(Teacher)
    if campus:
        query = query.filter(Teacher.campus == campus)
    if group_name:
        query = query.filter(Teacher.group_name == group_name)
    if keyword:
        query = query.filter(Teacher.name.contains(keyword) | Teacher.username.contains(keyword))

    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return {
        "code": 0,
        "data": {
            "total": total,
            "items": [
                {
                    "id": t.id,
                    "username": t.username,
                    "name": t.name,
                    "phone": t.phone,
                    "campus": t.campus,
                    "group_name": t.group_name,
                    "role": t.role.value,
                    "is_active": t.is_active,
                }
                for t in items
            ],
        },
        "message": "ok",
    }


@router.post("")
def create_teacher(
    username: str = Form(...),
    name: str = Form(...),
    phone: str = Form(""),
    campus: str = Form(""),
    group_name: str = Form(""),
    role: str = Form("teacher"),
    initial_password: str = Form(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    existing = db.query(Teacher).filter(Teacher.username == username).first()
    if existing:
        return {"code": 400, "data": {}, "message": "Username already exists"}

    teacher = Teacher(
        username=username,
        name=name,
        phone=phone,
        campus=campus,
        group_name=group_name,
        role=TeacherRole(role) if role in ["teacher", "leader"] else TeacherRole.TEACHER,
        password_hash=get_password_hash(initial_password),
    )
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return {"code": 0, "data": {"id": teacher.id}, "message": "ok"}


@router.post("/bulk-import")
def bulk_import_teachers(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    contents = file.file.read()
    errors = []
    success = 0
    total = 0

    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))
    except Exception as e:
        return {"code": 400, "data": {}, "message": f"Failed to parse file: {str(e)}"}

    required_cols = ["username", "name"]
    for col in required_cols:
        if col not in df.columns:
            return {"code": 400, "data": {}, "message": f"Missing required column: {col}"}

    for idx, row in df.iterrows():
        total += 1
        try:
            username = str(row.get("username", "")).strip()
            name = str(row.get("name", "")).strip()
            if not username or not name:
                errors.append({"row": idx + 2, "message": "username and name are required"})
                continue

            existing = db.query(Teacher).filter(Teacher.username == username).first()
            if existing:
                errors.append({"row": idx + 2, "message": f"Username {username} already exists"})
                continue

            teacher = Teacher(
                username=username,
                name=name,
                phone=str(row.get("phone", "")).strip(),
                campus=str(row.get("campus", "")).strip(),
                group_name=str(row.get("group_name", "")).strip(),
                role=TeacherRole(str(row.get("role", "teacher")).strip()) if str(row.get("role", "teacher")).strip() in ["teacher", "leader"] else TeacherRole.TEACHER,
                password_hash=get_password_hash(str(row.get("initial_password", "123456")).strip()),
            )
            db.add(teacher)
            success += 1
        except Exception as e:
            errors.append({"row": idx + 2, "message": str(e)})

    db.commit()
    return {"code": 0, "data": {"total": total, "success": success, "failed": len(errors), "errors": errors}, "message": "ok"}


@router.put("/{teacher_id}")
def update_teacher(
    teacher_id: int,
    name: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    campus: Optional[str] = Form(None),
    group_name: Optional[str] = Form(None),
    role: Optional[str] = Form(None),
    is_active: Optional[bool] = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        return {"code": 404, "data": {}, "message": "Teacher not found"}
    if name is not None:
        teacher.name = name
    if phone is not None:
        teacher.phone = phone
    if campus is not None:
        teacher.campus = campus
    if group_name is not None:
        teacher.group_name = group_name
    if role is not None:
        teacher.role = TeacherRole(role) if role in ["teacher", "leader"] else TeacherRole.TEACHER
    if is_active is not None:
        teacher.is_active = is_active
    db.commit()
    db.refresh(teacher)
    return {"code": 0, "data": {"id": teacher.id}, "message": "ok"}


@router.post("/{teacher_id}/reset-password")
def reset_password(
    teacher_id: int,
    new_password: str = Form(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        return {"code": 404, "data": {}, "message": "Teacher not found"}
    teacher.password_hash = get_password_hash(new_password)
    db.commit()
    return {"code": 0, "data": {}, "message": "ok"}
