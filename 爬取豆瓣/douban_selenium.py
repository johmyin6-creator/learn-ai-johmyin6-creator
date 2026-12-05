from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page=browser.new_page()
    for i in range(10):
        url=f"https://movie.douban.com/top250?start={i * 25}"
        page.goto(url=url,wait_until="domcontentloaded",timeout=30000)
        movies_list=page.locator('xpath=//*[@id="content"]/div/div[1]/ol/li')
        for movie in movies_list.all():
            movie_title=movie.locator('xpath=./div/div[2]/div[1]/a/span').first.inner_text()
            movie_url=movie.locator(
                    'xpath=.//div[@class="hd"]/a'
                ).first
            link =movie_url.get_attribute("href")
            print(movie_title,link)
    browser.close()