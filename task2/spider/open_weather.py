import os
import csv
import requests

hourly_vars = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation",
    "weather_code",
    "cloud_cover",
    "wind_speed_10m",
    "wind_direction_10m",
    "shortwave_radiation_instant",
    "is_day",
]  # 每小时的天气变量

daily_vars = [
    "temperature_2m_mean",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "sunshine_duration",
]  # 每天的天气变量
fieldnames = ["time"] + hourly_vars + daily_vars

csv_filename = "weather.csv"

is_file_exist = os.path.isfile(csv_filename)

with open(csv_filename, "a", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)

    if not is_file_exist:
        writer.writeheader()

    url = "https://archive-api.open-meteo.com/v1/archive?latitude=26.05942&longitude=119.198&start_date=2024-01-01&end_date=2024-12-31&daily=temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,sunshine_duration&hourly=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,cloud_cover,wind_speed_10m,wind_direction_10m,shortwave_radiation_instant,is_day&timezone=auto"
    # api的url是网站直接提供的
    response = requests.get(url)
    response.raise_for_status()
    response = response.json()
    hour_data = response["hourly"]
    day_data = response["daily"]

    for number, time in enumerate(hour_data["time"]):
        body = {}  # 储存写入的
        body["time"] = time
        for h_val in hourly_vars:
            if h_val == "is_day":
                # 原本is_day对应的值是1或0 但感觉有点奇怪 就用if改成is day/night了
                if hour_data[h_val][number] == 1:
                    body[h_val] = "is day"
                else:
                    body[h_val] = "is night"
            else:
                body[h_val] = hour_data[h_val][number]
        for d_val in daily_vars:
            day_number = (
                number // 24
            )  # 每24小时对应1天 直接用hour的数据去算天数 就不用再遍历day一次了
            body[d_val] = day_data[d_val][day_number]
        writer.writerow(body)
        print(f"{time}的天气数据已保存")

