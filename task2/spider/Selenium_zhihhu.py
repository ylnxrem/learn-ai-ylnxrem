import re
import os
import csv
import json
import time
from selenium import webdriver
from urllib.parse import urljoin
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC


def judge_question_number(driver, n):
    # 判断问题数量够不够
    target_n = n
    urls = driver.find_elements(
        By.XPATH,
        "//div[@class='List-item' and @tabindex='0']//a[@data-za-detail-view-id and @target='_blank' and @rel='opener']",
    )
    if len(urls) >= target_n:
        return urls[:target_n]
    driver.execute_script(
        "window.scrollTo(0, (document.body || document.documentElement).scrollHeight);"
    )
    return False


def judge_answer_number(driver, n):
    # 判断一个问题的回答数够不够
    target_n = n
    answers = driver.find_elements(
        By.XPATH, "//div[@class='List-item' and @tabindex='0']"
    )
    if len(answers) >= target_n:
        return answers[:target_n]
    driver.execute_script(
        "window.scrollTo(0, (document.body || document.documentElement).scrollHeight);"
    )
    return False


csv_filename = "Selenium_zhihu_text.csv"
fieldname = ["问题名", "问题内容", "回答信息"]

file_exists = os.path.isfile(csv_filename)

with open(csv_filename, "a", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldname)

    if not file_exists:
        writer.writeheader()

    options = Options()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    driver = webdriver.Edge(options=options)

    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": """
        Object.defineProperty(navigator, 'webdriver', {
        get: () => undefined
        })
        """},
    )

    question_links = []
    driver.get("https://www.zhihu.com/")
    with open("cookie.json", "r", encoding="utf-8") as f_cookies:
        cookies = json.load(f_cookies)

    for cookie in cookies:
        if "sameSite" in cookie:
            del cookie["sameSite"]
        driver.add_cookie(cookie)
    driver.get(
        "https://www.zhihu.com/search?q=%E9%97%AA%E5%85%89%E7%9A%84%E5%93%88%E8%90%A8%E7%BB%B4&search_source=History&utm_content=search_history&type=content"
    )

    question_links_els = WebDriverWait(driver, 15).until(
        lambda d: judge_question_number(d, 20), message="爬20个问题链接的时候超时了"
    )  # 显示等待爬20个链接
    question_links = [links.get_attribute("href") for links in question_links_els]  #

    count = 0  # 计数的

    for url in question_links:
        count += 1
        time.sleep(3)
        full_url = urljoin("https://www.zhihu.com/", url)
        driver.get(full_url)
        try:
            name_el = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//h1[@class='QuestionHeader-title']")
                )
            )
            question_name = driver.execute_script(
                "return arguments[0].textContent", name_el
            ).strip()
            try:  # 有些问题只有标题没有内容 防报错
                question_body = driver.find_elements(
                    By.XPATH, "//span[@itemprop='text']"
                )[0]
                question_body = question_body.text
            except IndexError:
                question_body = "无"

            try:  # 用来打开“全部回答”那个按键的
                all_answer_el = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//a[@data-za-detail-view-element_name='ViewAll']")
                    )
                )
                all_answer_relative_url = all_answer_el.get_attribute("href")
                all_answer_url = urljoin(
                    "https://www.zhihu.com/", all_answer_relative_url
                )
                time.sleep(1)
                driver.get(all_answer_url)
            except TimeoutException:
                pass

            try:
                answers = WebDriverWait(driver, 10).until(
                    lambda d: judge_answer_number(d, 10)
                )
            except TimeoutException:
                answers = driver.find_elements(
                    By.XPATH, "//div[@class='List-item' and @tabindex='0']"
                )
            body = ""  # 存回答信息的
            for answer_el in answers:
                answer_text = answer_el.find_elements(
                    By.XPATH, ".//span[@itemprop='text']"
                )
                for content_el in answer_text:
                    content = re.sub(
                        r"[^\u4e00-\u9fa5a-zA-Z0-9]", "", content_el.text
                    )  # 只留汉字和英文
                    body += content
            writer.writerow(
                {
                    "问题名": question_name,
                    "问题内容": question_body,
                    "回答信息": body,
                }
            )
        except TimeoutException:
            print(f"爬取第{count}个问题时失败 {full_url}")
            pass
