import os
import time
import requests

dirs_name="BWiki_PR"
os.makedirs(dirs_name,exist_ok=True)

api_url = "https://wiki.biligame.com/blhx/api.php"

headers = {"User-Agent": "MyCrawler/1.0 (contact: 13376869323@163.com)"}

category={
    "Category:方案舰娘":"PR"
}
params={
    "action":"query",
    "list":"categorymembers",
    "cmtitle":"Category:方案舰娘",
    "cmlimit":"500",
    "format":"json",
    "formatversion":"2",
    "maxlag":"5",
}
response=requests.get(api_url,params=params,headers=headers).json()
characters=response["query"]["categorymembers"]

time.sleep(1)

for character in characters:
    pageid=character["pageid"]
    title=character["title"]
    cha_params={
        "action":"parse",
        "pageid":pageid,
        "prop":"wikitext",
        "format":"json",
        "formatversion":"2",
        "maxlag":"5"
    }
    cha_res=requests.get(api_url,params=cha_params,headers=headers).json()
    with open(f"{dirs_name}/{title}.txt","w",encoding="utf-8") as f:
        f.write(str(cha_res))
    time.sleep(1)
    break
