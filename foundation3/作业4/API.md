# 拾页接口文档

默认地址为 `http://127.0.0.1:8000`。请求体和响应均使用 JSON。完整的请求参数定义也可在运行后的 [OpenAPI](http://127.0.0.1:8000/openapi.json) 查看。

## 接口速查

| 方法 | 路径 | 请求示例 | 成功响应 |
| --- | --- | --- | --- |
| POST | `/api/todos` | `{"title":"完成报告","tags":["学习","紧急"]}` | 201，新增事项，初始为待办 |
| GET | `/api/todos/{id}` | `/api/todos/1` | 200，单条事项 |
| GET | `/api/todos` | `?status=pending&q=报告&tag=学习&page=1&page_size=7` | 200，分页结果 |
| PATCH | `/api/todos/{id}` | `{"completed":true}` 或 `{"completed":false}` | 200，更新后的事项 |
| PATCH | `/api/todos/{id}` | `{"title":"修改报告","tags":["学习"]}` | 200，更新后的事项 |
| PATCH | `/api/todos` | `{"completed":true}` 或 `{"completed":false}` | 200，实际改变状态的条数 |
| DELETE | `/api/todos/{id}` | `/api/todos/1` | 200，`{"affected":1}` |
| DELETE | `/api/todos` | 必传 `?status=completed`、`?status=pending` 或 `?status=all` | 200，逻辑删除条数 |
| GET | `/api/summary` | 无参数 | 200，各状态和各标签的全局数量 |

路径里的 `{id}` 要替换为事项编号。单条修改允许同时更新标题、标签和完成状态，未传字段保留原值。标签每次整体替换，空数组会清除标签。批量修改和删除均返回 `{"affected":数量}`，不受关键词、标签和分页条件影响。

## 参数与结果

- `title` 去掉首尾空格后为 1～160 个字符。标签为字符串数组，最多 8 项，每项 1～20 个字符，不含中英文逗号，自动去重。新建时可以省略标签。
- `completed` 使用布尔值。单条 PATCH 至少提供一个字段，禁止传入 null。
- 列表 `status` 默认为 `all`，另有 `pending` 和 `completed`。可与标题子串 `q`、精确标签 `tag` 组合，条件取交集。百分号和下划线按字面匹配。所有结果按编号降序。
- `page` 从 1 开始，最大 1000000。每页数量 `page_size` 默认 10，范围为 1～100。超出末页返回空数组。页面每页显示 7 条。
- `created_at` 使用 UTC。软删除写入 `deleted_at`，之后列表、统计和批量写入都会忽略该行。再次按编号查询、修改或删除返回 404。字段校验失败返回 422，错误信息在 `detail` 中。

例如第一次在空库中创建一条事项，再查询第一页时，响应结构如下。单条接口直接返回其中的事项对象。

```json
{
  "items": [
    {"id":1,"title":"完成报告","tags":["学习","紧急"],"completed":false,"created_at":"2026-12-25T08:00:00Z"}
  ],
  "total":1,
  "page":1,
  "page_size":10
}
```

## 用 PowerShell 验证一条事项的完整流程

以下命令只操作刚创建的那一条数据。服务需在另一个终端运行。

```powershell
$base = 'http://127.0.0.1:8000/api/todos'
$item = Invoke-RestMethod -Method Post -Uri $base -ContentType 'application/json' -Body '{"title":"Review","tags":["study"]}'
$url = "$base/$($item.id)"
Invoke-RestMethod -Method Patch -Uri $url -ContentType 'application/json' -Body '{"completed":true}'
Invoke-RestMethod -Uri "${base}?status=completed&tag=study&page=1&page_size=7"
Invoke-RestMethod -Method Delete -Uri $url
```

批量删除的验证请使用 [API 自动测试](tests/api_test.py)，它只操作临时数据库。
