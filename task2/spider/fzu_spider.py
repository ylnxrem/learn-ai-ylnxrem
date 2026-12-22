import re
import os
import csv
import time
import requests

from lxml import etree

from urllib.parse import urljoin


def get_announcer(text_list):
    for i in text_list:
        match = re.search(r"【(.*?)】", i)  # 找到被【】框住的通知人
        if match:
            announcer = match.group(1).strip()
            return announcer


csv_filename = "fzu_notices.csv"
fieldnames = ["通知人", "标题", "发布时间", "详细链接", "正文", "附件信息"]

file_exists = os.path.isfile(csv_filename)

with open(csv_filename, mode="a", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)

    if not file_exists:
        writer.writeheader()

    for i in range(30):
        time.sleep(1)
        if i == 0:
            base_url = "https://jwch.fzu.edu.cn/jxtz.htm"

            response = requests.get(base_url)
            response.encoding = "utf-8"

        else:
            base_url = f"https://jwch.fzu.edu.cn/jxtz/{216-i}.htm"

            response = requests.get(base_url)
            response.encoding = "utf-8"
        tree_page = etree.HTML(response.text)  # 构建目录的DOM树

        all_lits = tree_page.xpath(
            '//ul[@class="list-gl"]/li'
        )  # 找到每个通知的<li>盒子

        for li in all_lits:
            announcer = get_announcer(li.xpath("./text()"))
            title = li.xpath("string(./a)")

            relative_url = li.xpath("./a/@href")[0]
            url = urljoin(base_url, relative_url)  # 拼接通知的具体url
            post_time = li.xpath("./span/text()")[0]
            text = requests.get(url)  # 具体通知页
            tree_text = etree.HTML(text.content)  # 构建通知页的DOM树

            content_nodes = tree_text.xpath('//div[@class="xl_news"]')
            if content_nodes:
                body_node = content_nodes[0]  # 提取正文
                etree.strip_elements(
                    body_node, "style", "script", with_tail=False
                )  # 删掉word表格等等转到网页html里面没用的盒子

                main_body = body_node.xpath("string(.)")
                main_body = re.sub(
                    r"[^\u4e00-\u9fa5a-zA-Z0-9，。！？]", "", main_body
                )  # 只保留汉字 英文字母和逗号等常见符号
            else:
                main_body = "" 

            word = {
                "通知人": announcer,
                "标题": title,
                "发布时间": post_time,
                "详细链接": url,
                "正文": main_body,
                "附件信息": "无附件",
            }
            all_attachments = tree_text.xpath(
                '//ul[@style="list-style-type:none;"]/li'
            )  # 找到所有附件盒子

            if all_attachments:
                attachment_list = []
                for attachment in all_attachments:
                    attachment_name = attachment.xpath("./a/text()")[0]

                    attachment_relative_url = attachment.xpath("./a/@href")[0]
                    attachment_url = urljoin(url, attachment_relative_url)

                    attachment_initial_id = attachment.xpath("./span/@id")[0]
                    attachment_id = re.search(r"\d+", attachment_initial_id).group()

                    attachment_downloads = requests.get(
                        f"https://jwch.fzu.edu.cn/system/resource/code/news/click/clicktimes.jsp?wbnewsid={attachment_id}&owner=1744984858&type=wbnewsfile&randomid=nattach"
                    ).json()["wbshowtimes"]

                    attachment_list.append(
                        {
                            "附件名称": attachment_name,
                            "下载链接": attachment_url,
                            "下载次数": attachment_downloads,
                        }
                    )
                    save_dir = "attachments"
                    os.makedirs(save_dir, exist_ok=True)

                    safe_name = re.sub(r'[\\/:*?"<>|]', "_", attachment_name)
                    save_path = os.path.join(save_dir, safe_name)
                    res = requests.get(attachment_url)
                    with open(save_path, "wb") as f_attachment:
                        f_attachment.write(res.content)
                        print(f"{attachment_name}已保存")
                word["附件信息"] = str(attachment_list)
            writer.writerow(word)
            print(f"第{i+1}页的{title}通知已保存")  # 用来确认进度的
            time.sleep(1)
