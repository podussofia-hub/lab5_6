
import csv

INPUT_FILE = "life_expectancy.csv"
OUTPUT_FILE = "search_results.csv"
HEADERS = ["Country", "Year", "Life expectancy (years)"]


def read_csv():
    with open(INPUT_FILE, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")

        if reader.fieldnames != HEADERS:
            raise ValueError("Некоректна структура CSV-файлу.")

        data = list(reader)

        if not data:
            raise ValueError("CSV-файл не містить даних.")

        return data


def input_countries():
    while True:
        text = input("Введіть назви країн англійською через ';': ")

        countries = [name.strip() for name in text.split(";")]

        if all(name and any(char.isalpha() for char in name)
               and all(char.isalpha() or char in " -',.()&’"
                       for char in name)
               for name in countries):
            return countries

        print("Некоректне введення. Введіть назви країн повторно.")


def search_countries(data, countries):
    results = []

    for country in countries:
        found = False

        for row in data:
            if row["Country"].casefold() == country.casefold():
                if row not in results:
                    results.append(row)

                found = True

        if not found:
            print(f"Для країни '{country}' дані не знайдено.")

    return results


def save_results(results):
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=HEADERS, delimiter=";"
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nРезультати збережено у файл {OUTPUT_FILE}")


def main():
    try:
        data = read_csv()
        countries = input_countries()
        results = search_countries(data, countries)

        print("\nРезультати пошуку:")
        print("-" * 50)

        if results:
            for row in results:
                print(f"{row['Country']}; {row['Year']}; "
                      f"{row['Life expectancy (years)']} років")
        else:
            print("Жодного запису не знайдено.")

        save_results(results)

    except FileNotFoundError as error:
        print(f"Файл не знайдено: {error.filename}")

    except OSError as error:
        print(f"Помилка роботи з файлами: {error}")

    except (ValueError, KeyError, TypeError, csv.Error) as error:
        print(f"Помилка оброблення даних: {error}")


if __name__ == "__main__":
    main()
