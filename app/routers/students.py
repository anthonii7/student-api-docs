from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.student import Student
from app.schemas.student import (
    MessageResponse,
    StudentCreate,
    StudentPatch,
    StudentResponse,
    StudentUpdate,
)

router = APIRouter(prefix="/students", tags=["Students"])

# reusable error docs
NOT_FOUND = {404: {"description": "No student with that id"}}
DUPLICATE = {409: {"description": "That email is already registered"}}
INVALID = {422: {"description": "Validation error (bad field values)"}}


def get_student_or_404(db: Session, student_id: int) -> Student:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


def save_student(db: Session, student: Student) -> Student:
    """commit, or 409 if the email is already taken (email is unique)"""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    db.refresh(student)
    return student


@router.post(
    "",
    response_model=StudentResponse,
    status_code=201,
    summary="Create a student",
    responses={**DUPLICATE, **INVALID},
)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    """
    Add a new student.

    - **name**: required, 1-100 characters
    - **email**: required, has to be unique
    - **major**: optional
    - **gpa**: optional, between 0.0 and 4.0
    """
    db_student = Student(**student.model_dump())
    db.add(db_student)
    return save_student(db, db_student)


@router.get("", response_model=list[StudentResponse], summary="List students")
def list_students(
    major: Optional[str] = Query(default=None, description="Only this major (not case sensitive)"),
    min_gpa: Optional[float] = Query(default=None, ge=0.0, le=4.0, description="Only students at or above this GPA"),
    db: Session = Depends(get_db),
):
    """
    Get all students, with optional filters.

    - **major**: e.g. `Computer Science`
    - **min_gpa**: e.g. `3.5`
    - Both filters can be used together
    """
    query = db.query(Student)
    if major:
        query = query.filter(Student.major.ilike(major))
    if min_gpa is not None:
        query = query.filter(Student.gpa >= min_gpa)
    return query.all()


@router.get(
    "/{student_id}",
    response_model=StudentResponse,
    summary="Get one student",
    responses={**NOT_FOUND},
)
def get_student(student_id: int, db: Session = Depends(get_db)):
    """
    Look up a single student by id.

    - Returns **404** if the id doesn't exist
    """
    return get_student_or_404(db, student_id)


@router.put(
    "/{student_id}",
    response_model=StudentResponse,
    summary="Replace a student",
    responses={**NOT_FOUND, **DUPLICATE, **INVALID},
)
def replace_student(student_id: int, data: StudentUpdate, db: Session = Depends(get_db)):
    """
    Replace every field of a student.

    - **name** and **email** are required
    - Leaving out **major** or **gpa** clears them (that's how PUT works)
    - Use PATCH if you only want to change one field
    """
    db_student = get_student_or_404(db, student_id)
    for field, value in data.model_dump().items():
        setattr(db_student, field, value)
    return save_student(db, db_student)


@router.patch(
    "/{student_id}",
    response_model=StudentResponse,
    summary="Update part of a student",
    responses={**NOT_FOUND, **DUPLICATE, **INVALID},
)
def update_student(student_id: int, data: StudentPatch, db: Session = Depends(get_db)):
    """
    Change only the fields you send.

    - Example: `{"gpa": 3.5}` changes just the GPA
    - Everything you leave out stays the same
    """
    db_student = get_student_or_404(db, student_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(db_student, field, value)
    return save_student(db, db_student)


@router.delete(
    "/{student_id}",
    response_model=MessageResponse,
    summary="Delete a student",
    responses={**NOT_FOUND},
)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    """
    Remove a student for good.

    - Returns a confirmation message
    - Returns **404** if the id doesn't exist
    """
    db_student = get_student_or_404(db, student_id)
    db.delete(db_student)
    db.commit()
    return {"message": f"Student {student_id} deleted"}
