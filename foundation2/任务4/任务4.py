import requests
import csv
import json

url="https://archive-api.open-meteo.com/v1/archive"

hourly_info=[
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation",
    "weather_code",
    "cloud_cover",
    "wind_speed_10m",
    "wind_direction_10m",
    "shortwave_radiation_instant",
    "is_day"
]
daily_info=[
    "temperature_2m_mean",
"temperature_2m_max",
"temperature_2m_min",
"precipitation_sum",
"sunshine_duration",
]

params={
    "latitude":26.05942,
    "longitude":119.198,
    "start_date":"2024-01-01",
    "end_date":"2024-12-31",
    "hourly":','.join(hourly_info),
    "daily":','.join(daily_info),
    "timezone":"auto"
}
def save_content(filename,table,fields):
    keys=['time']+fields
    headers=["cloud_cover_total"if key=="cloud_cover" else key for key in keys ]
    with open(filename,"w",encoding="utf-8",newline="")as file:
        writer=csv.writer(file)
        writer.writerow(headers)
        for i in range(len(table['time'])):
            row=[]
            for key in keys:
                row.append(table[key][i])
            writer.writerow(row)

def get_response(url):
    response=requests.get(url,params=params)
    return response
if __name__=="__main__":
    response=get_response(url)
    response.raise_for_status()
    informations=response.json()
    save_content("./foundation2/任务4/weather_2024_hourly.csv",informations['hourly'],hourly_info)
    save_content("./foundation2/任务4/weather_2024_daily.csv",informations['daily'],daily_info)
