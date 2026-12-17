import pandas as pd
from urllib.parse import urlparse
from collections import Counter
from datetime import datetime
import os
import json

# Пути к файлам
DATA_FILE = "data/phishing_data.csv"
REPORT_FILE = "reports/report.txt"
METADATA_FILE = "reports/monitoring_metadata.json"

# Проверяем наличие файлов
if not os.path.exists(DATA_FILE):
    print("Файл с данными не найден!")
    exit()

if not os.path.exists(METADATA_FILE):
    print("Файл с метаданными мониторинга не найден!")
    exit()

# Загружаем данные
df = pd.read_csv(DATA_FILE)

# Загружаем время мониторинга
with open(METADATA_FILE, "r", encoding="utf-8") as file:
    metadata = json.load(file)

start_time = metadata["start_time"]
finish_time = metadata["finish_time"]

# Количество уникальных URL
unique_urls = df["URL"].nunique()

# Определяем домены
df["Domain"] = df["URL"].apply(
    lambda url: urlparse(str(url)).netloc.lower()
)

# Список брендов для приблизительного анализа
brands = [
    "facebook", "google", "microsoft",
    "apple", "amazon", "paypal",
    "netflix", "instagram", "telegram",
    "whatsapp", "binance", "steam"
]

def detect_brand(domain):
    for brand in brands:
        if brand in domain:
            return brand.capitalize()
    return "Unknown"

# Определяем предполагаемые бренды
df["Detected_Brand"] = df["Domain"].apply(detect_brand)

# Подсчитываем бренды
brand_counts = Counter(
    brand for brand in df["Detected_Brand"]
    if brand != "Unknown"
)

top_brands = brand_counts.most_common(3)

# Формируем отчёт
report = []

report.append("OPENPHISH MONITORING REPORT")
report.append("=" * 40)
report.append(f"Start time: {start_time}")
report.append(f"Finish time: {finish_time}")
report.append(f"Duration: {metadata['duration']}")
report.append(f"Unique URLs: {unique_urls}")
report.append(f"Total records: {len(df)}")

report.append("\nTOP 3 DETECTED BRANDS:")

if top_brands:
    for brand, count in top_brands:
        report.append(f"{brand}: {count}")
else:
    report.append("No brands detected")

report.append("\nNOTE:")
report.append(
    "Brand identification is approximate and based on URL domains."
)

# Сохраняем отчёт
os.makedirs("reports", exist_ok=True)

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    file.write("\n".join(report))

# Сохраняем дополненную таблицу
df.to_csv(
    "data/phishing_analyzed.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n".join(report))
print("\nAnalysis completed successfully!")
print("Report saved to:", REPORT_FILE)
