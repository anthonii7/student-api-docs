# Student Records API - Documentation

Module 5 exercise: polishing the auto-generated docs for my student CRUD API.

## What changed for the docs

| Where | What I added |
|---|---|
| `app/main.py` | Title, Markdown description, version, contact, and tag descriptions (`Students`, `Health`) |
| `app/schemas/student.py` | `examples` on fields and a `json_schema_extra` example on every response model |
| `app/routers/students.py` | A `summary` and a Markdown docstring on every endpoint, plus `responses` for 404 / 409 / 422 |

Only codes the API really returns are documented (no 401, since there's no login on this one).

## Run it

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then check:
- http://127.0.0.1:8000/docs (Swagger UI)
- http://127.0.0.1:8000/redoc (ReDoc)
- http://127.0.0.1:8000/openapi.json (the raw OpenAPI spec)
