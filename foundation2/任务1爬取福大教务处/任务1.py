import re
import requests
import csv
from lxml import etree
from urllib.parse import urljoin
from pathlib import Path

file_name=Path(__file__).parent/"jiaowuchu.csv"

def get_page_url(page:int,url="https://jwch.fzu.edu.cn/jxtz" )->str:
    new_url=""
    if page==1:
        new_url=url+".htm"
    else:
        new_url=f"{url}/{217-page}.htm"
    return new_url

def get_text(url):
    response=requests.get(url, timeout=15)
    response.raise_for_status()
    return etree.HTML(response.content, base_url=response.url)

def get_notices(text):
    notices=[]
    content_list=text.xpath("/html/body/div[1]/div[2]/div[2]/div/div/div[3]/div[1]/ul/li")
    for content in content_list:
        href=content.xpath("string(./a/@href)").strip()
        if href:
            publisher="".join(content.xpath("./text()")).strip()
            notices.append((urljoin(text.base, href), publisher))
    return notices

def get_title(text):
    title=text.xpath("string(/html/body/div/div[2]/div[2]/form/div/div[1]/div/div[1]/h4)").strip()
    return title

def get_body_text(text):
    body_text=text.xpath('//*[@id="vsb_content"]//text()')
    return ''.join(body_text).strip()

def get_date(text):
    date=re.search(r"(?P<date>\d{4}-\d{2}-\d{2})",text.xpath("string(/html/body/div/div[2]/div[2]/form/div/div[1]/div/div[2]/div[1]/span[1])"))
    return date.group('date') if date else ""

def get_fujian(text):
    fujians=[]
    fujians_text=text.xpath("/html/body/div/div[2]/div[2]/form/div/div[1]/div/ul/li")
    if not fujians_text:
        return None
    for fujian_text in fujians_text:
        fujian_title=fujian_text.xpath('string(./a)')
        fujian_id=re.search(r"(?P<id>\d+)",fujian_text.xpath('string(./span/@id)')).group('id')
        fujian_url = urljoin(text.base, fujian_text.xpath("string(./a/@href)"))
        count_url=f"https://jwch.fzu.edu.cn/system/resource/code/news/click/clicktimes.jsp?wbnewsid={fujian_id}&owner=1744984858&type=wbnewsfile&randomid=nattach"
        fujian_count=requests.get(count_url,timeout=15).json()['wbshowtimes']
        fujians.append({
            "fujian_title":fujian_title,
            "fujian_url":fujian_url,
            "fujian_count":fujian_count
        })
    return fujians

if __name__=="__main__":

    informations=[]
    for i in range(1, 51):
        page_text=get_text(get_page_url(i))
        for url, publisher in get_notices(page_text):
            text=get_text(url)
            title=get_title(text)
            body_text=get_body_text(text)
            date=get_date(text)
            fujian=get_fujian(text)
            informations.append({
                "通知标题":title,
                "正文内容":re.sub(r"[()（）\r\n]", "", body_text),
                "链接":url,
                "日期":date,
                "发布人":publisher,
                "附件信息":fujian,
            })
        print(f"第{i}页已经爬取完毕！")
    with open(file_name,'w',encoding="utf-8-sig",newline="")as f:
        fieldnames=['通知标题','发布人','正文内容','链接','日期','附件信息']
        writer=csv.DictWriter(f,fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(informations)
