import csv
import json
import re
import time
import requests
from pathlib import Path

file_path=Path(__file__).parent

res = requests.post(
    "https://summer.ospp.ac.cn/api/getProList",
    json={"pageNum": 1, "pageSize": 200, "lang": "zh"},
)
projects = res.json()["rows"]
print(f"项目数量：{len(projects)}")
rows = []
for p in projects:
    res = requests.post(
        "https://summer.ospp.ac.cn/api/getProDetail",
        json={"programId": p["programCode"], "type": "org"},
    )
    detail = res.json()
    tags = [x[1] for x in json.loads(p["techTag"])]
    desc = re.sub(r"<[^>]+>", "", detail["programDesc"] or "")
    reqs = detail.get("outputRequirement") or []
    output = "\n".join(x["title"] for x in reqs if x and x.get("title"))
    rows.append([
        p["programName"],
        p["difficulty"],
        "、".join(tags),
        desc,
        output,
    ])
    print("已获取：", p["programName"])
    time.sleep(1)

# 3. 保存 CSV
with open(file_path/"projects.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["项目名", "项目难度", "技术领域标签", "项目简述", "项目产出要求"])
    writer.writerows(rows)

print("完成")