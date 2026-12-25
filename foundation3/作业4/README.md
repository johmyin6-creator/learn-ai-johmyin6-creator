# 拾页 · 待办清单

Foundation 3 作业 4。一个在本机运行的单用户清单应用。FastAPI 同时提供 JSON 接口和 Vue 3 页面，SQLite 保存事项。无需 Node.js、外部数据库或单独的前端开发服务器。

![拾页桌面版，使用临时测试数据](preview.png)

## Windows 上运行

在 PowerShell 中从仓库根目录进入作业目录。后面的命令都在此目录执行。首次安装需要联网，建议使用 Python 3.11 或以上版本，本机实测为 3.14.5。

```powershell
Set-Location .\foundation3\作业4
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

已有虚拟环境且装好依赖时只需要最后一条命令。打开[清单页面](http://127.0.0.1:8000/)或[交互接口文档](http://127.0.0.1:8000/docs)。Swagger UI 的资源需要联网，离线时可读[本地接口文档](API.md)。按 Ctrl+C 停止。端口被占用时，把命令和访问地址里的 8000 同时改为 8001。

在 Linux 或 macOS 上进入相同目录后运行以下命令。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir -r requirements.txt
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

## 第一次使用

1. 点“新建事项”，输入标题。可以点选常用标签，也可以输入多个自定义标签，用中文或英文逗号分隔。
2. 勾选左侧方框切换完成状态。点标题或铅笔图标修改标题和标签。
3. 用菜单切换全部、待办、已完成。点标签进一步筛选，搜索框可输入标题的一部分或 `#12` 这样的事项编号。底部按钮翻页。
4. 单条删除需确认。批量操作按状态覆盖所有页，忽略搜索和标签条件。确认前请看清影响条数。删除后页面不提供恢复入口。

截图中的数据仅用于演示。首次运行会在作业目录生成空数据库 `todo.sqlite3`。停止服务后可以复制该文件备份。项目没有账号和权限系统，请仅在本机使用。

## 自动检查

在作业目录里运行，不需要先启动服务。

```powershell
.\.venv\Scripts\python.exe tests\api_test.py
```

测试脚本会临时启动一个本机 HTTP 服务，使用系统分配的端口和独立的 SQLite 文件。看到 `PASS` 表示断言通过。测试结束自动关闭服务并清理测试库，不会清空日常清单。

## 代码与提交材料

- [接口和参数](API.md) · [开发复盘](复盘.md) · [本次作业对话](对话记录.md)
- [路由和输入校验](backend/main.py) · [数据访问](backend/db.py) · [接口测试](tests/api_test.py)
- [页面](web/index.html) · [交互](web/app.js) · [样式](web/style.css) · [插画](web/hills.svg)
- Vue 3.5.22 的生产构建保存在 `web/vue.global.prod.js`，随附 [MIT 许可](web/LICENSE)。手写前端使用原生 HTML、CSS 和 Vue 3 全局构建。
