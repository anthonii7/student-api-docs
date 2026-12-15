from fastapi import FastAPI

from app.database import Base, engine
from app.models import student  # imported so Base knows about the Student table
from app.routers import students

Base.metadata.create_all(bind=engine)

tags_metadata = [
    {
        "name": "Students",
        "description": "Create, read, update, and delete student records. Emails must be unique.",
    },
    {
        "name": "Health",
        "description": "Quick check that the API is up.",
    },
]

# the description is kept flush left so Markdown renders it (indenting 4+ spaces = code block)
description = """
A simple student records API built with FastAPI, SQLAlchemy, and SQLite.

## What you can do
* **Create** a student (emails have to be unique)
* **List** students and filter by `major` or `min_gpa`
* **Update** a student with PUT (replace everything) or PATCH (change only some fields)
* **Delete** a student

## Status codes you'll see
* `201` - student created
* `404` - no student with that id
* `409` - that email is already registered
* `422` - the data didn't pass validation (like a GPA over 4.0)
"""

app = FastAPI(
    title="Student Records API",
    description=description,
    version="1.0.0",
    contact={"name": "Anthony", "url": "https://github.com/anthonii7"},
    openapi_tags=tags_metadata,
)

app.include_router(students.router)


@app.get("/", tags=["Health"], summary="Check the API is running")
def root():
    """
    Quick health check.

    - Returns the app name
    - Points you to `/docs`
    """
    return {"app": "Student Records API", "docs": "/docs"}
