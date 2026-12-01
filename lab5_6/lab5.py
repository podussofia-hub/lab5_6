
import requests
import json
import csv

INDICATOR = "SP.DYN.LE00.IN"
YEAR = "2019"
JSON_FILE = "life_expectancy.json"
CSV_FILE = "life_expectancy.csv"
HEADERS = ["Country", "Year", "Life expectancy (years)"]

URL = (
    f"https://api.worldbank.org/v2/country/all/"
    f"indicator/{INDICATOR}?date={YEAR}&format=json&per_page=500"
)

COUNTRIES_URL = "https://api.worldbank.org/v2/country?format=json&per_page=500"


def get_data(url):
    response = requests.get(url, timeout=30)

    if response.status_code != 200:
        raise ValueError(f"Помилка HTTP: {response.status_code}")

    data = response.json()

    if (not isinstance(data, list) or len(data) != 2
            or not isinstance(data[0], dict)
            or not isinstance(data[1], list) or not data[1]):
        raise ValueError("Дані відсутні або мають некоректний формат.")

    if int(data[0].get("pages", 1)) != 1:
        raise ValueError("Не всі дані отримано. Перевірте параметр per_page.")

    return data


def save_json(data):
    with open(JSON_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    print(f"Створено файл {JSON_FILE}")


# Перетворення JSON-даних у CSV та їх збереження
def save_csv(data, country_data):
    country_codes = {
        item["id"] for item in country_data[1]
        if item["region"]["value"] != "Aggregates"
    }

    csv_data = []

    for item in data[1]:
        if item["countryiso3code"] not in country_codes:
            continue

        country = item["country"]["value"]
        year = item["date"]
        value = item["value"]

        if value is None:
            continue

        if (not isinstance(country, str) or not country.strip()
                or year != YEAR or item["indicator"]["id"] != INDICATOR
                or not isinstance(value, (int, float))
                or not 0 < value <= 120):
            raise ValueError("Виявлено некоректний запис у даних.")

        csv_data.append([country, year, value])

    if not csv_data:
        raise ValueError("Немає даних для збереження у CSV.")

    with open(CSV_FILE, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(HEADERS)
        writer.writerows(csv_data)

    print(f"Створено файл {CSV_FILE}")
    print(f"Кількість збережених записів: {len(csv_data)}")


def print_results():
    for filename in (JSON_FILE, CSV_FILE):
        print(f"\nЗміст файлу {filename}:")
        print("-" * 50)

        with open(filename, "r", encoding="utf-8") as file:
            print(file.read())



def main():
    try:
        data = get_data(URL)
        country_data = get_data(COUNTRIES_URL)

        print("Дані успішно отримано.")

        save_json(data)
        save_csv(data, country_data)
        print_results()

    except requests.exceptions.RequestException as error:
        print(f"Помилка виконання HTTP-запиту: {error}")

    except OSError as error:
        print(f"Помилка роботи з файлами: {error}")

    except (ValueError, KeyError, TypeError) as error:
        print(f"Помилка оброблення даних: {error}")


if __name__ == "__main__":
    main()
