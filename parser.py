import requests
import pandas as pd
import time
import os
import json
from datetime import datetime

# Источник фишинговых URL
SOURCE_URL = "https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt"

# Настройки мониторинга
INTERVAL = 300
DURATION = 3600

# Пути к файлам
DATA_FILE = "data/phishing_data.csv"
METADATA_FILE = "reports/monitoring_metadata.json"

# Создание папок
os.makedirs("data", exist_ok=True)
os.makedirs("reports", exist_ok=True)

# Хранилище собранных данных
collected_data = {}

# Время начала мониторинга
start_time = datetime.now()

# Используем монотонные часы для контроля продолжительности
monitoring_start = time.monotonic()
end_timestamp = monitoring_start + DURATION

# Время следующего запроса
next_check = monitoring_start

print("=" * 50)
print("OPENPHISH MONITORING STARTED")
print("Start time:", start_time.strftime("%Y-%m-%d %H:%M:%S"))
print("Monitoring duration: 1 hour")
print("Request interval: 5 minutes")
print("=" * 50)

while time.monotonic() < end_timestamp:

    check_time = datetime.now()
    remaining_time = end_timestamp - time.monotonic()

    try:
        response = requests.get(
            SOURCE_URL,
            timeout=max(0.1, min(30, remaining_time))
        )

        response.raise_for_status()

        urls = response.text.splitlines()
        new_urls = 0

        for url in urls:
            url = url.strip()

            if not url:
                continue

            if url not in collected_data:

                collected_data[url] = {
                    "URL": url,
                    "Brand": "Unknown",
                    "First_seen": check_time.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    "Last_checked": check_time.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    "Source": "OpenPhish Community Feed"
                }

                new_urls += 1

            else:

                collected_data[url]["Last_checked"] = (
                    check_time.strftime("%Y-%m-%d %H:%M:%S")
                )

        # Сохранение собранных данных
        df = pd.DataFrame(collected_data.values())

        df.to_csv(
            DATA_FILE,
            index=False,
            encoding="utf-8-sig"
        )

        print(f"\nCheck time: {check_time}")
        print(f"URLs received: {len(urls)}")
        print(f"New unique URLs: {new_urls}")
        print(f"Total unique URLs: {len(collected_data)}")

    except requests.RequestException as error:

        print("Connection error:", error)

    # Планирование следующего запроса
    next_check += INTERVAL

    sleep_time = next_check - time.monotonic()
    remaining_time = end_timestamp - time.monotonic()

    if sleep_time > 0 and remaining_time > 0:
        time.sleep(min(sleep_time, remaining_time))


# Время окончания мониторинга
finish_time = datetime.now()

# Сохранение метаданных
metadata = {
    "start_time": start_time.strftime("%Y-%m-%d %H:%M:%S.%f"),
    "finish_time": finish_time.strftime("%Y-%m-%d %H:%M:%S.%f"),
    "duration": "1 hour"
}

with open(METADATA_FILE, "w", encoding="utf-8") as file:

    json.dump(
        metadata,
        file,
        ensure_ascii=False,
        indent=4
    )


# Итоговая информация
print("\n" + "=" * 50)
print("MONITORING FINISHED")
print("Start:", start_time)
print("Finish:", finish_time)
print("Unique URLs:", len(collected_data))
print("Saved to:", DATA_FILE)
print("Metadata saved to:", METADATA_FILE)
print("=" * 50)
