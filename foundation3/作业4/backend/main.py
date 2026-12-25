from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints, field_validator

from . import db

Status = Literal["all", "pending", "completed"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20, pattern=r"^[^,，]+$")]
Tags = Annotated[list[Tag], Field(max_length=8)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")

    @field_validator("tags", check_fields=False)
    @classmethod
    def unique(cls, value):
        return list(dict.fromkeys(value)) if value else value


class Create(Input):
    title: Title
    tags: Tags = Field(default_factory=list)


class Edit(Input):
    title: Title | None = None
    tags: Tags | None = None
    completed: StrictBool | None = None


class Batch(Input):
    completed: StrictBool


def require(value):
    if not value:
        raise HTTPException(404, "事项不存在或已删除")
    return value


def create_app(path=db.ROOT / "todo.sqlite3"):
    @asynccontextmanager
    async def lifespan(app):
        db.init(path)
        yield

    api = FastAPI(title="拾页 · 待办接口", lifespan=lifespan, redoc_url=None)

    @api.get("/api/summary")
    def summary():
        with db.connect(path) as conn:
            return db.summary(conn)

    @api.get("/api/todos")
    def listing(status: Status = "all", q: str = Query("", max_length=160),
                tag: str = Query("", max_length=20), page: int = Query(1, ge=1, le=1000000),
                page_size: int = Query(10, ge=1, le=100)):
        with db.connect(path) as conn:
            return db.listing(conn, status, q.strip(), tag.strip(), page, page_size)

    @api.post("/api/todos", status_code=201)
    def create(data: Create):
        with db.connect(path) as conn:
            return db.create(conn, data)

    @api.get("/api/todos/{todo_id}")
    def get_one(todo_id: int):
        with db.connect(path) as conn:
            return require(db.find(conn, todo_id))

    @api.patch("/api/todos/{todo_id}")
    def update(todo_id: int, data: Edit):
        changes = data.model_dump(exclude_unset=True)
        if not changes or None in changes.values():
            raise HTTPException(422, "请提供非空修改字段")
        with db.connect(path) as conn:
            return require(db.edit(conn, todo_id, changes))

    @api.patch("/api/todos")
    def update_all(data: Batch):
        with db.connect(path) as conn:
            return {"affected": db.set_all(conn, data.completed)}

    @api.delete("/api/todos/{todo_id}")
    def delete_one(todo_id: int):
        with db.connect(path) as conn:
            return {"affected": require(db.remove(conn, todo_id=todo_id))}

    @api.delete("/api/todos")
    def delete_many(status: Status):
        with db.connect(path) as conn:
            return {"affected": db.remove(conn, status)}

    api.mount("/", StaticFiles(directory=db.ROOT / "web", html=True), name="web")
    return api


app = create_app()
