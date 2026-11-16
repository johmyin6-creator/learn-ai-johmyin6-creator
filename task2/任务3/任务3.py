import requests
from pathlib import Path
import json
cookie = Path("cookie.txt").read_text().strip()
url="https://summer.ospp.ac.cn/api/getOrgList"
headers={
    "user-agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0",
    "Referer": "https://summer.ospp.ac.cn/org/projectlist?lang=zh&pageNum=1&pageSize=50",
     "Accept":"application/json, text/plain, */*",
    "cookie":cookie
}
payload = {"pageNum": 1, "pageSize": 50, "lang": "zh"}
response=requests.post(url,headers=headers,json=payload,timeout=30)
response.raise_for_status()
data = response.json() 
print("数据类型：", type(data))

if isinstance(data, dict):
    for key, value in data.items():
        print("字段：", key, "类型：", type(value).__name__)
        print("内容预览：", str(value)[:300])
elif isinstance(data, list):
    print("列表长度：", len(data))
    print("第一条：", data[0] if data else "空列表")
with open("task2/任务3/open summer.json","w",encoding="utf-8") as f:
     json.dump(data, f, ensure_ascii=False, indent=2)
