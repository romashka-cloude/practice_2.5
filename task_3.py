import json
import requests
import sqlite3

URL = "https://www.cbr-xml-daily.ru/daily_json.js"
DB_FILE = "resource/currency_groups.db"

class CurrencyMonitor:
    def __init__(self):
        self.rates = self.load_rates()
        self.conn = sqlite3.connect(DB_FILE)
        self.create_groups_table()

    def load_rates(self):
        response = requests.get(URL)
        data = response.json()
        return data['Valute']

    def show_all_rates(self):
        for code, info in self.rates.items():
            print(f"{code}: {info['Name']} - {info['Value']} руб.")

    def show_rate_by_code(self, code):
        code = code.upper()
        if code in self.rates:
            info = self.rates[code]
            print(f"{code}: {info['Name']} - {info['Value']} руб.")
        else:
            print(f"Валюта с кодом {code} не найдена.")

    def create_groups_table(self):
        cursor = self.conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS groups (
        name TEXT PRIMARY KEY,
        currencies TEXT
        )
        ''')
        self.conn.commit()

    def load_groups(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT name, currencies FROM groups")
        rows = cursor.fetchall()
        groups_dict = {}
        for name, currencies_str in rows:
            if currencies_str:
                values = json.loads(currencies_str)
            else:
                values = {}
            groups_dict[name] = values
        return groups_dict

    def save_groups(self, name, currencies_list):
        cursor = self.conn.cursor()
        currencies_json = json.dumps(currencies_list)
        cursor.execute('''
        INSERT OR REPLACE INTO groups (name, currencies)
        VALUES (?, ?)
        ''', (name, currencies_json))
        self.conn.commit()

    def delete_group(self, name):
        cursor = self.conn.cursor()
        cursor.execute('''
        DELETE FROM groups WHERE name = ?''', (name,))
        self.conn.commit()

    def show_groups(self):
        groups = self.load_groups()
        if not groups:
            print("Групп не создано.")
            return
        for name, codes in groups.items():
            if codes:
                codes_str = ','.join(codes)
            else:
                codes_str = 'пустая'
            print(f"Группа {name}: {codes_str}.")

    def add_group(self, name):
        groups = self.load_groups()
        if name in groups:
            print("Группа с таким именем уже  существует!")
            return
        self.save_groups(name, [])
        print(f"Группа {name} создана.")

    def add_currency_to_group(self, group_name, currency_code):
        currency_code = currency_code.upper()
        groups = self.load_groups()
        if group_name not in groups:
            print("Группа не найдена.")
            return
        if currency_code not in self.rates:
            print("Валюта с таким кодом не найдена.")
            return
        if currency_code in groups[group_name]:
            print("Валюта уже есть в группе.")
            return
        groups[group_name].append(currency_code)
        self.save_groups(group_name, groups[group_name])
        print(f"Валюта {currency_code} добавлена в группу '{group_name}'.")

    def remove_currency_from_group(self, group_name, currency_code):
        currency_code = currency_code.upper()
        groups = self.load_groups()
        if group_name not in groups:
            print("Групп не найдено.")
            return
        if currency_code not in groups[group_name]:
            print("Валюта не найдена в группе.")
            return
        groups[group_name].remove(currency_code)
        self.save_groups(group_name, groups[group_name])
        print(f"Валюта {currency_code} удалена из группы '{group_name}'.")

def main():
    monitor = CurrencyMonitor()
    while True:
        print("\n=== Мониторинг курсов валют ===")
        print("1. Показать все курсы валют")
        print("2. Показать курс валюты по коду")
        print("3. Создать группу валют")
        print("4. Показать все группы")
        print("5. Добавить валюту в группу")
        print("6. Удалить валюту из группы")
        print("7. Выход")

        choice = input("Выберите действие: ")

        if choice == '1':
         monitor.show_all_rates()
        elif choice == '2':
         code = input("Введите код валюты: ").strip()
         monitor.show_rate_by_code(code)
        elif choice == '3':
         name = input("Введите имя группы: ").strip()
         monitor.add_group(name)
        elif choice == '4':
         monitor.show_groups()
        elif choice == '5':
         group_name = input("Введите имя группы: ").strip()
         currency_code = input("Введите код валюты: ").strip()
         monitor.add_currency_to_group(group_name, currency_code)
        elif choice == '6':
         group_name = input("Введите имя группы: ").strip()
         currency_code = input("Введите код валюты: ").strip()
         monitor.remove_currency_from_group(group_name, currency_code)
        elif choice == '7':
         print("Выход из программы.")
         monitor.conn.close()
         break
        else:
         print("Неверный выбор. Попробуйте ещё раз.")

if __name__ == "__main__":
    main()
