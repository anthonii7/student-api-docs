from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100, description="Full name", examples=["Maria Lopez"])
    email: str = Field(min_length=3, max_length=255, description="Must be unique", examples=["maria@school.edu"])
    major: Optional[str] = Field(default=None, max_length=100, examples=["Computer Science"])
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0, description="0.0 to 4.0", examples=[3.8])


class StudentUpdate(BaseModel):
    """PUT - full replacement, name and email are required"""
    name: str = Field(min_length=1, max_length=100, examples=["Maria Lopez"])
    email: str = Field(min_length=3, max_length=255, examples=["maria.lopez@school.edu"])
    major: Optional[str] = Field(default=None, max_length=100, examples=["Data Science"])
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0, examples=[3.9])


class StudentPatch(BaseModel):
    """PATCH - everything optional, only send what changes"""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[str] = Field(default=None, min_length=3, max_length=255)
    major: Optional[str] = Field(default=None, max_length=100)
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0, examples=[3.5])


class StudentResponse(BaseModel):
    id: int
    name: str
    email: str
    major: Optional[str]
    gpa: Optional[float]

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "Maria Lopez",
                "email": "maria@school.edu",
                "major": "Computer Science",
                "gpa": 3.8,
            }
        },
    )


class MessageResponse(BaseModel):
    message: str

    model_config = ConfigDict(json_schema_extra={"example": {"message": "Student 1 deleted"}})
