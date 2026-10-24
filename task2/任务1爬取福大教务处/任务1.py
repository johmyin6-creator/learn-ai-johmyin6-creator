import re
import requests
import random
import csv
import pandas as pd
from lxml import etree
from urllib.parse import urljoin
def get_page_url(page:int,url="https://jwch.fzu.edu.cn/jxtz" )->str:
    new_url=""
    if page==1:
        new_url=url+".htm"
    else:
        new_url=f"{url}/{217-page}.htm"
    return new_url

def get_url_list(url):
    url_list=[]
    response=requests.get(url)
    text= etree.HTML(response.content)
    #text = re.sub(r"[()（）\[\]【】〖〗{}｛｝]", "", text)
    content_list=text.xpath("/html/body/div[1]/div[2]/div[2]/div/div/div[3]/div[1]/ul/li")
    for content in content_list:
        href = content.xpath("string(./a/@href)").strip()
        if href:
            url_list.append(urljoin(response.url, href))
    return url_list

def get_title(url):
    response=requests.get(url)
    text=etree.HTML(response.content)
    title=text.xpath("string(/html/body/div/div[2]/div[2]/form/div/div[1]/div/div[1]/h4)").strip()
    return title

def get_body_text(url):
    response=requests.get(url)
    text=etree.HTML(response.content)
    body_text=text.xpath('//*[@id="vsb_content"]//text()')
    return ''.join(body_text).strip()

def get_date(url):
    response=requests.get(url)
    text=etree.HTML(response.content)
    date=re.search(r"(?P<date>\d{4}-\d{2}-\d{2})",text.xpath("string(/html/body/div/div[2]/div[2]/form/div/div[1]/div/div[2]/div[1]/span[1])"))
    return date.group('date') if date else ""

def get_fujian(url):
    fujians=[]
    response=requests.get(url)
    text=etree.HTML(response.content)
    fujians_text=text.xpath("/html/body/div/div[2]/div[2]/form/div/div[1]/div/ul/li")
    if not fujians_text:
        return None
    for fujian_text in fujians_text:
        fujian_title=fujian_text.xpath('string(./a)')
        fujian_id=re.search(r"(?P<id>\d+)",fujian_text.xpath('string(./span/@id)')).group('id')
        fujian_url = urljoin(response.url, fujian_text.xpath("string(./a/@href)"))
        count_url=f"https://jwch.fzu.edu.cn/system/resource/code/news/click/clicktimes.jsp?wbnewsid={fujian_id}&owner=1744984858&type=wbnewsfile&randomid=nattach"
        fujian_count=requests.get(count_url,timeout=15).json()['wbshowtimes']
        fujians.append({
            "fujian_title":fujian_title,
            "fujian_url":fujian_url,
            "fujian_count":fujian_count
        })
    return fujians

def get_publisher(url):
    response=requests.get(url)
    text=etree.HTML(response.content)
    notice_items = text.xpath("//div[1]/div[2]/div[2]/div/div/div[3]/div[1]/ul/li")
    for item in notice_items:
        publisher= "".join(item.xpath("./text()")).strip()
    print(publisher)
    return publisher

if __name__=="__main__":

    informations=[]
    for i in range(1, 51):
        page_url=get_page_url(i)
        get_publisher(page_url)
    #     url_list=get_url_list(page_url)
    #     for url in url_list:
    #         get_publisher(url)
    #         title=get_title(url)
    #         body_text=get_body_text(url)
    #         date=get_date(url)
    #         fujian=get_fujian(url)
    #         informations.append({
    #             "title":title,
    #             "body_text":body_text,
    #             "url":url,
    #             "date":date,
    #             "fujian":fujian,
    #         })
        
    # df=pd.DataFrame(informations)
    # df.to_csv("福大教务处.csv",index=False,encoding="utf-8-sig")

            
