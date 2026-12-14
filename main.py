from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.request import urlopen
import xml.etree.ElementTree as ET
import json 
import pandas as pd
from search_funcs import post_one, post_group, get, delete

url = "https://tass.ru/rss/v2.xml"
file = Path(__file__).with_name("news.csv")


def get_news():
    with urlopen(url, timeout=15) as response:
        feed = ET.parse(response)

    rows = []
    for item in feed.findall("channel/item"):
        try:
            date = parsedate_to_datetime(item.findtext("pubDate"))
            rows.append({
                "Дата": date.strftime("%Y-%m-%d"),
                "Время": date.strftime("%H:%M:%S"),
                "Заголовок": item.findtext("title").strip(),
                "Рубрика": item.findtext("category", ""),
                "Ссылка": item.findtext("link").strip()
            })
        except Exception as error:
            print(error)
            continue
    return rows


if __name__ == "__main__":
    try:
        news = pd.read_csv(file)
    except FileNotFoundError:
        news = pd.DataFrame()

    while True:
        print("\n1. Обновить новости\n2. Показать последние 10\n3. Выйти")
        choice = input("Выбор: ").strip()

        if choice == "1":
            try:
                result = get_news()
                post_group(path="news", content=result)
                updated = pd.concat([news, pd.DataFrame(result)], ignore_index=True)
                updated = updated.drop_duplicates("Ссылка", keep="last")
                updated = updated.sort_values(["Дата", "Время"], ascending=False)
                updated.to_csv(file, index=False, encoding="utf-8-sig")
                print("Добавлено:", len(updated) - len(news), "Всего:", len(updated))
                news = updated
            except Exception as error:
                print(error)
        elif choice == "2":
            print(news.head(10).to_string(index=False) if not news.empty else "Новостей пока нет")
        elif choice == "3":
            break
