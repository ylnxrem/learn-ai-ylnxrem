import re
import os
import csv
import requests

save_dir = "申请书"
os.makedirs(save_dir, exist_ok=True)

fieldname = ["社区", "项目名", "项目难度", "技术领域标签", "项目简述", "项目产出要求"]
csv_filename = "summer_projects.csv"


file_exists = os.path.isfile(csv_filename)
with open(csv_filename, "a", encoding="utf-8-sig") as f1:
    writer = csv.DictWriter(f1, fieldname)

    if not file_exists:
        writer.writeheader()

    for i in range(1, 2):
        payload = {"pageNum": i, "pageSize": 8}
        headers = {
            "user-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36 Edg/157.0.0.0",
            "content-type": "application/json",
        }
        response = requests.post(
            "https://summer.ospp.ac.cn/api/getOrgList", json=payload, headers=headers
        )
        text = response.json()

        for community in text["rows"]:  # 社区是row对应的值

            if community["programNum"] != 0:
                # 只找有项目的社区
                org_detail_url = "https://summer.ospp.ac.cn/api/getOrgDetail"
                project_payload = {"orgId": community["anchor"]}
                project_response = requests.post(
                    org_detail_url, headers=headers, json=project_payload
                ).json()

                for project in project_response["project_list"]:
                    body = {}
                    pro_detail_id = project["programCode"]
                    pro_detail_url = "https://summer.ospp.ac.cn/api/getProDetail"  # 这个接口才有产出要求
                    detail_payload = {"programId": pro_detail_id, "type": "org"}
                    detail_response = requests.post(
                        pro_detail_url, json=detail_payload, headers=headers
                    ).json()

                    body["社区"] = community["title"]
                    body["项目名"] = detail_response["programName"]
                    body["项目难度"] = detail_response["difficulty"]
                    body["技术领域标签"] = detail_response["techTag"]
                    body["项目简述"] = detail_response["programDesc"]
                    body["项目产出要求"] = detail_response["outputRequirement"]

                    writer.writerow(body)

                    print(f"{body["社区"]}的{body['项目名']}保存成功")  # 记录一手进度

                    download_hearers = {
                        "user-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36 Edg/157.0.0.0"
                    }
                    save_name = re.sub(r'[\\/:*?"<>|]', "_", body["项目名"]) + ".pdf"
                    save_path = os.path.join(save_dir, save_name)
                    with open(save_path, "wb") as f2:
                        pdf = requests.get(
                            f"https://summer.ospp.ac.cn/previewPdf/{pro_detail_id}"
                        )
                        f2.write(pdf.content)
                        print(f'{body["项目名"]}的申请书保存成功')
