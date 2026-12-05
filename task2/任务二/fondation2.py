import json
from pathlib import Path
from playwright.sync_api import sync_playwright
import re
from urllib.parse import urljoin
cookie_file = Path(__file__).with_name("zhihu_cookies.json")

def set_cookie(context, page, cookie_file):
    if cookie_file.exists():
        cookies = json.loads(cookie_file.read_text(encoding="utf-8"))
        context.add_cookies(cookies)

    page.goto("https://www.zhihu.com/")

    input("请在浏览器中完成登录，确认已登录后，回到终端按回车……")

    
    cookies = context.cookies("https://www.zhihu.com/")
    cookie_file.write_text(
        json.dumps(cookies, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        ignore_default_args=["--enable-automation"],
        args=["--disable-blink-features=AutomationControlled"],
    )
    context = browser.new_context()
    page = context.new_page()
    set_cookie(context, page, cookie_file)
    page.goto("https://www.zhihu.com/topic/19554298/top-answers", wait_until="domcontentloaded")
    page.mouse.move(600, 400)
    for _ in range(4):
        page.mouse.wheel(0, 800)
        page.wait_for_timeout(300)
    topics = page.locator('div[role="list"] > div.TopicFeedItem')
    topics.first.wait_for(state="attached", timeout=10_000)
    print(len(topics.all()))
    for i in range(topics.count()):
        topic=topics.nth(i)
        title=topic.locator('xpath=./div/div/h2/div/a')
        print(f"话题:{title.inner_text()}")
        #点击展开评论按钮
        #//*[@id="TopicMain"]/div[4]/div/div/div/div[2]/div/div/div[3]/div/div/div[2]/div[2]/div
        try:
            topic.get_by_role('button',name=re.compile(r"\d+\s*条评论")).click()
        except:
            print("尚未有评论\n")
            continue
        comments=topic.locator('xpath=./div/div/div[3]/div/div/div[2]/div[2]/div/div[@data-id]')
        comments.first.wait_for(state="visible")
        for j in range(min(comments.count(),10)):
            comment=comments.nth(j)
            print(comment.locator('xpath=./div[1]/div[2]/div[2]').inner_text())
        topic.get_by_role('button',name="收起评论").click()
        print("\n")

    browser.close()