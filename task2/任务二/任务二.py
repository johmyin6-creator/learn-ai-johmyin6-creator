import json
from pathlib import Path
from playwright.sync_api import sync_playwright
import re
from urllib.parse import urljoin
import time
cookie_file = Path(__file__).with_name("zhihu_cookies.json")


def set_cookie(context, page, cookie_file):

    # 下次运行时，自动加载之前保存的 Cookie
    if cookie_file.exists():
        cookies = json.loads(cookie_file.read_text(encoding="utf-8"))
        context.add_cookies(cookies)

    page.goto("https://www.zhihu.com/")

    input("请在浏览器中完成登录，确认已登录后，回到终端按回车……")

    # 自动读取 Cookie，自动生成合法 JSON
    cookies = context.cookies("https://www.zhihu.com/")
    cookie_file.write_text(
        json.dumps(cookies, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


# 你的爬取代码接在这里，继续使用 page
with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        ignore_default_args=["--enable-automation"],
        args=["--disable-blink-features=AutomationControlled"],
    )
    context = browser.new_context()
    page = context.new_page()
    set_cookie(context, page, cookie_file)
    topics = []
    links = page.locator('a[href*="//www.zhihu.com/question/"]')
    for i in range(links.count()):
        link = links.nth(i)
        title = link.inner_text()
        href = link.get_attribute("href")
        url = urljoin(page.url, href)
        if not title or not url:
            continue
        topics.append({"url": url, "title": title})
        if len(topics) > 3:
            break
    for topic in topics:
        new_url = topic["url"].strip()
        title = topic["title"].strip()
        detail_page=context.new_page()
        try:
            time.sleep(2)
            detail_page.goto(new_url,wait_until="domcontentloaded")
            buttons=detail_page.get_by_role("button",name=re.compile(r"\d+\s*条评论"))
            print(f"正在打开{new_url}")
            print(f"问题:{title}\n")
            buttons.nth(0).click()
            comments = detail_page.locator(".CommentContent")
            comments.first.wait_for(state="visible", timeout=10000)
            for answer in comments.all():
                print(f"回答：\n{answer.inner_text()}")
        finally:
            detail_page.close()
    # 暂停，方便观察浏览器

    browser.close()
