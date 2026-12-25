import csv
import json
import time
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

cookie_file = Path(__file__).with_name("zhihu_cookies.json")

file_path=Path(__file__).parent

def login(context, page):
    if cookie_file.exists():
        cookies = json.loads(cookie_file.read_text(encoding="utf-8"))
        context.add_cookies(cookies)
    page.goto("https://www.zhihu.com/")
    input("登录完成后按回车...")
    cookies = context.cookies("https://www.zhihu.com/")
    cookie_file.write_text(json.dumps(cookies, ensure_ascii=False, indent=2), encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        ignore_default_args=["--enable-automation"],
        args=["--disable-blink-features=AutomationControlled"],
    )
    context = browser.new_context()
    page = context.new_page()
    login(context, page)
    # 打开话题页，往下滚动加载更多问题
    page.goto("https://www.zhihu.com/topic/19554298/top-answers")
    page.wait_for_timeout(2000)
    page.mouse.move(600, 400)
    for _ in range(30):
        page.mouse.wheel(0, 800)
        page.wait_for_timeout(400)

    # 获取问题列表
    topics = page.locator('div[role="list"] > div.TopicFeedItem')
    questions = []
    for i in range(topics.count()):
        link = topics.nth(i).locator('a[href*="/question/"]')
        if link.count() == 0:
            continue
        href = link.first.get_attribute("href")
        if not href:
            continue
        url = urljoin(page.url, href).split("/answer/")[0]
        title = link.first.text_content().strip()
        if url not in [q["url"] for q in questions]:
            questions.append({"title": title, "url": url})
        if len(questions) == 20:
            break
    print(f"问题数：{len(questions)}")

    # 爬每个问题的具体内容和回答
    rows = []
    for q in questions:
        page.goto(q["url"])
        page.wait_for_timeout(2000)
        detail = ""
        box = page.locator("div.QuestionRichText")
        if box.count() > 0:
            detail = box.first.inner_text().strip()
        for _ in range(10):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(500)
        answers = page.locator("div.AnswerItem")
        count = 0
        for j in range(answers.count()):
            if count == 10:
                break
            text = answers.nth(j).locator("div.RichContent-inner").first.inner_text().strip()
            if text:
                rows.append([q["title"], detail, text])
                count += 1
        print(f"{q['title']} 的回答数：{count}")
        time.sleep(1)
    # 保存 CSV
    with open(file_path/"zhihu_answers.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["问题名", "问题具体内容", "回答信息"])
        writer.writerows(rows)
    browser.close()
