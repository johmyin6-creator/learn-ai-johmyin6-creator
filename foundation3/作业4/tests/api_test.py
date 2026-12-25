"""运行真实 HTTP 请求。端口由系统分配，测试库在作业 4 内自动清理。"""
import json
import socket
import sqlite3
import sys
import tempfile
import threading
import time
from contextlib import closing, contextmanager
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, ProxyHandler

import uvicorn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.main import create_app


@contextmanager
def server():
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".test-") as folder, socket.socket() as sock:
        path = Path(folder) / "test.sqlite3"
        sock.bind(("127.0.0.1", 0))
        host = "http://127.0.0.1:" + str(sock.getsockname()[1])
        service = uvicorn.Server(uvicorn.Config(create_app(path), log_level="warning"))
        thread = threading.Thread(target=service.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(200):
                if service.started:
                    break
                time.sleep(0.05)
            else:
                raise RuntimeError("测试服务未能启动")
            yield host, path
        finally:
            service.should_exit = True
            thread.join(10)


def test_api(host, path):
    client = build_opener(ProxyHandler({}))

    def call(method, suffix="", body=None, expected=200, **query):
        url = host + "/api/todos" + suffix + ("?" + urlencode(query) if query else "")
        data = json.dumps(body).encode() if body is not None else None
        req = Request(url, data, {"Content-Type": "application/json"}, method=method)
        try:
            res = client.open(req, timeout=5)
        except HTTPError as error:
            res = error
        with res:
            result = json.load(res)
            assert res.status == expected, (method, suffix, res.status, result)
            return result

    assert call("GET")["total"] == 0
    for title in ("", "  ", "a"*161):
        call("POST", body={"title": title}, expected=422)
    call("GET", page=0, expected=422)
    call("GET", page_size=101, expected=422)
    call("DELETE", expected=422)
    for i in range(5):
        result = call("POST", body={"title": f"  Test 练习 {i}  ", "tags": ["学习", "学习", "工作"]}, expected=201)
        assert result["tags"] == ["学习", "工作"] and result["title"] == f"Test 练习 {i}"
    assert call("GET", page=2, page_size=2, q="test", tag="学习")["items"][0]["id"] == 3
    assert call("GET", q="%")["total"] == 0
    assert call("GET", tag="学")["total"] == 0
    assert call("GET", "/1")["id"] == 1
    call("PATCH", "/1", {}, 422)
    call("PATCH", "/1", {"tags": None}, 422)
    call("PATCH", "/1", {"title": "更新", "tags": ["紧急"], "completed": True})
    assert call("GET", status="completed", tag="紧急", q="更")["total"] == 1
    assert call("GET", status="pending")["total"] == 4
    call("PATCH", "/1", {"completed": False, "tags": []})
    assert call("GET", "/1")["tags"] == []
    assert call("DELETE", "/1")["affected"] == 1
    call("GET", "/1", expected=404)
    call("DELETE", "/1", expected=404)
    call("PATCH", "/1", {"title": "不可写"}, 404)
    assert call("GET", q="更新")["total"] == 0
    assert call("PATCH", body={"completed": True})["affected"] == 4
    with closing(sqlite3.connect(path)) as conn:
        assert conn.execute("SELECT title,completed FROM todos WHERE id=1 AND deleted_at IS NOT NULL").fetchone() == ("更新", 0)
    assert call("PATCH", body={"completed": False})["affected"] == 4
    call("PATCH", "/2", {"completed": True})
    assert call("DELETE", status="completed")["affected"] == 1
    call("PATCH", "/3", {"completed": True})
    assert call("DELETE", status="pending")["affected"] == 2
    assert call("GET")["items"][0]["id"] == 3
    with client.open(host+"/api/summary", timeout=5) as res:
        stats = json.load(res)
        assert stats["all"] == stats["completed"] == 1 and len(stats["tags"]) == 2
    assert call("DELETE", status="all")["affected"] == 1
    assert call("GET")["total"] == 0
    with closing(sqlite3.connect(path)) as conn:
        assert conn.execute("SELECT count(*) FROM todos WHERE deleted_at IS NOT NULL").fetchone()[0] == 5
    print("PASS: CRUD, paging, filters, batch operations, validation, soft delete")


if __name__ == "__main__":
    with server() as args:
        test_api(*args)
