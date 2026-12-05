import requests
import csv
import time
from lxml import etree
from pathlib import Path


def get_notifier_title_date_link(url, headers, pagenum):
    """
    提取通知信息中的「通知人」（如：质量办、计划科）、标题、日期、详情链接，并将这些信息保存到一个CSV文件中，文件名为notifier_title_date_link.csv
    """
    response = requests.get(url, headers=headers)
    response.encoding = "utf-8"
    html_text = response.text
    tree = etree.HTML(html_text)
    notice_items = tree.xpath("//div[1]/div[2]/div[2]/div/div/div[3]/div[1]/ul/li")
    with open(
        "./notifier_title_date_link.csv", "a", encoding="utf-8-sig", newline=""
    ) as f:
        fieldname = ["通知人", "标题", "链接", "日期"]
        writer = csv.DictWriter(f, fieldname)
        for item in notice_items:
            data = {}
            notifier = "".join(item.xpath("./text()")).strip()
            title = item.xpath("./a/@title")[0]
            link = "https://jwch.fzu.edu.cn/" + item.xpath("./a/@href")[0]
            date = "".join(item.xpath("./span//text()")).strip()
            data["通知人"] = notifier
            data["标题"] = title
            data["链接"] = link
            data["日期"] = date
            writer.writerow(data)
        print(f"第{pagenum}页数据已保存")
        time.sleep(3)  # 添加延时，避免过快请求导致被封禁


def get_attachment_download_count(id: str):
    url = "https://jwch.fzu.edu.cn/system/resource/code/news/click/clicktimes.jsp"
    attachment_id = id[7:]  # id为nattach16766705格式，提取id中的数字部分
    params = {
        "wbnewsid": attachment_id,
        "owner": "1744984858",
        "type": "wbnewsfile",
        "randomid": "nattach",
    }
    response = requests.get(url, params=params)
    times = response.json()["wbshowtimes"]
    time.sleep(0.5)
    return times


def get_notice_details(headers):
    """
    爬取通知详情的 HTML，可能存在「附件」，提取附件名、附件下载次数、附件链接码，有能力请尽可能将附件爬取下来。
    """
    with open(
        "./notifier_title_date_link.csv", "r", encoding="utf-8-sig", newline=""
    ) as f:  # 详情链接在这个 CSV文件
        reader = csv.DictReader(f)
        links = list(reader)[
            0:10
        ]  # 先爬取前10条通知的详情，后续可以根据需要调整爬取数量
    with open("./attachment_details.csv", "w", encoding="utf-8-sig", newline="") as f:
        fieldname = ["附件名称", "下载次数", "链接码"]
        writer = csv.DictWriter(f, fieldname)
        writer.writeheader()
    for row in links:
        link = row["链接"]
        response = requests.get(link, headers=headers)
        response.encoding = "utf-8"
        html_text = response.text
        tree = etree.HTML(html_text)
        attachment_list = tree.xpath("//div/div[2]/div[2]/form/div/div[1]/div/ul/li")
        with open(
            "./attachment_details.csv", "a", encoding="utf-8-sig", newline=""
        ) as f:
            fieldname = ["附件名称", "下载次数", "链接码"]
            writer = csv.DictWriter(f, fieldname)
            for attachment in attachment_list:
                attachment_name = attachment.xpath("./a/text()")[0]
                attachment_download_count_id = attachment.xpath("./span/@id")[0]
                attachment_download_count = get_attachment_download_count(
                    attachment_download_count_id
                )
                attachment_link_code = (
                    "https://jwch.fzu.edu.cn" + attachment.xpath("./a/@href")[0]
                )
                data = {
                    "附件名称": attachment_name,
                    "下载次数": attachment_download_count,
                    "链接码": attachment_link_code,
                }
                writer.writerow(data)
                print(f"{attachment_name}的详情已保存")
            time.sleep(0.5)
    print("附件详情已保存到attachment_details.csv文件中！")


def download_attachment(headers):
    with open("./attachment_details.csv", "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        attachments_list = list(reader)
    Path("./attachments").mkdir(exist_ok=True)
    for attachment in attachments_list:
        attachment_name = attachment["附件名称"]
        attachment_download_link = attachment["链接码"]
        response = requests.get(attachment_download_link, headers=headers)
        with open(f"./attachments/{attachment_name}", "wb") as f:
            f.write(response.content)
        print(f"{attachment_name}已下载")
        time.sleep(0.5)


def main():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36 Edg/145.0.0.0"
    }
    with open(
        "./notifier_title_date_link.csv", "a", encoding="utf-8-sig", newline=""
    ) as f:
        fieldname = ["通知人", "标题", "链接", "日期"]
        writer = csv.DictWriter(f, fieldname)
        writer.writeheader()
    for pagenum in range(1, 26):  # 共25页，每页20条通知，共500条通知
        if pagenum == 1:
            url = "https://jwch.fzu.edu.cn/jxtz.htm"  # 教务处第1页的URL
        else:
            url = f"https://jwch.fzu.edu.cn/jxtz/{209-pagenum}.htm"  # 教务处其他页的URL，因为URL中的页码是倒序的，所以需要用209减去当前页码来得到正确的URL
        get_notifier_title_date_link(url, headers, pagenum)
    print("数据已保存到notifier_title_date_link.csv文件中！")
    get_notice_details(headers)
    download_attachment(headers)


if __name__ == "__main__":
    main()
