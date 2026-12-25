"""数据库操作。每次请求使用独立连接，所有可见记录都经过 active_todos。"""
import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"all": "1", "pending": "completed=0", "completed": "completed=1"}


@contextmanager
def connect(path):
    with closing(sqlite3.connect(path, timeout=5)) as db:
        db.row_factory = sqlite3.Row
        with db:
            yield db


def init(path):
    with connect(path) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '[]',
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                deleted_at TEXT
            );
            CREATE VIEW IF NOT EXISTS active_todos AS
                SELECT id,title,tags,completed,created_at FROM todos WHERE deleted_at IS NULL;
        """)


def item(row):
    return dict(row) | {"tags": json.loads(row["tags"]), "completed": bool(row["completed"]),
                        "created_at": row["created_at"].replace(" ", "T") + "Z"}


def find(db, todo_id):
    row = db.execute("SELECT * FROM active_todos WHERE id=?", (todo_id,)).fetchone()
    return item(row) if row else None


def listing(db, status, q, tag, page, size):
    clauses, args = [SCOPE[status]], []
    if q:
        clauses.append("instr(lower(title),lower(?))>0")
        args.append(q)
    if tag:
        clauses.append("EXISTS (SELECT 1 FROM json_each(tags) WHERE value=?)")
        args.append(tag)
    source = " FROM active_todos WHERE " + " AND ".join(clauses)
    db.execute("BEGIN")
    total = db.execute("SELECT count(*)" + source, args).fetchone()[0]
    rows = db.execute("SELECT *" + source + " ORDER BY id DESC LIMIT ? OFFSET ?",
                      [*args, size, (page-1)*size])
    return {"items": [item(r) for r in rows], "total": total, "page": page, "page_size": size}


def summary(db):
    db.execute("BEGIN")
    total, done = db.execute("SELECT count(*),coalesce(sum(completed),0) FROM active_todos").fetchone()
    tags = db.execute("""SELECT value AS name,count(*) AS count
                         FROM active_todos,json_each(tags) GROUP BY value ORDER BY count DESC,value""")
    return {"all": total, "completed": done, "pending": total-done, "tags": [dict(t) for t in tags]}


def create(db, data):
    cur = db.execute("INSERT INTO todos(title,tags) VALUES(?,?)",
                     (data.title, json.dumps(data.tags, ensure_ascii=False)))
    return find(db, cur.lastrowid)


def edit(db, todo_id, changes):
    # 仅使用固定列名，用户输入全部作为参数传入。
    columns, args = [], []
    for key in ("title", "tags", "completed"):
        if key in changes:
            columns.append(key + "=?")
            value = changes[key]
            args.append(json.dumps(value, ensure_ascii=False) if key == "tags" else value)
    cur = db.execute("UPDATE todos SET " + ",".join(columns) +
                     " WHERE id=? AND deleted_at IS NULL", [*args, todo_id])
    return find(db, todo_id) if cur.rowcount else None


def set_all(db, completed):
    return db.execute("""UPDATE todos SET completed=?
                         WHERE deleted_at IS NULL AND completed<>?""", (completed, completed)).rowcount


def remove(db, status="all", todo_id=None):
    sql = "UPDATE todos SET deleted_at=CURRENT_TIMESTAMP WHERE deleted_at IS NULL AND " + SCOPE[status]
    if todo_id is not None:
        return db.execute(sql + " AND id=?", (todo_id,)).rowcount
    return db.execute(sql).rowcount
