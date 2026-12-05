import requests
import csv
import re
from lxml import etree
headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
}
for i in range(5):
    
    url=f"https://movie.douban.com/top250?start={i*25}&filter="
    response=requests.get(url,headers=headers)
    if response.status_code!=200:
        print("requests wrong!")
        response.raise_for_status()
    tree=etree.HTML(response.text)
    movies_list=tree.xpath('//*[@id="content"]/div/div[1]/ol/li')
    for movie in movies_list:
        link=movie.xpath('.//div[@class="hd"]/a/@href')[0]
        title=movie.xpath('.//span[@class="title"]/text()')[0]
        print(f"链接🔗:{link},电影名称：{title}")
        print()