import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


class Drink:
    def __init__(self, name, alcohol_content, stock):
        self.name = name
        self.alcohol_content = alcohol_content
        self.stock = stock


class Cocktail:
    def __init__(self, name, ingredients, price):
        self.name = name
        self.ingredients = ingredients
        self.price = price


class DrinkDataBase:
    def __init__(self):
        self.conn = sqlite3.connect('resource/drinks.db')
        self.create_tables()

    def create_tables(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS drinks (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    alcohol_content REAL,
                    stock INTEGER
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS cocktails (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    ingredients TEXT,
                    price REAL
                )
            """)

    def add_drink(self, drink):
        with self.conn:
            self.conn.execute("""
                INSERT INTO drinks (name, alcohol_content, stock)
                VALUES (?, ?, ?)
            """, (drink.name, drink.alcohol_content, drink.stock))

    def add_cocktail(self, cocktail):
        with self.conn:
            self.conn.execute("""
                INSERT INTO cocktails (name, ingredients, price)
                VALUES (?, ?, ?)
            """, (cocktail.name, cocktail.ingredients, cocktail.price))

    def get_drink_by_name(self, name):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM drinks WHERE name = ?", (name,))
        row = cur.fetchone()
        if row:
            return Drink(row[1], row[2], row[3])
        return None

    def update_drink_stock(self, name, new_stock):
        with self.conn:
            self.conn.execute("UPDATE drinks SET stock = ? WHERE name = ?", (new_stock, name))

    def get_cocktail_by_name(self, name):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM cocktails WHERE name = ?", (name,))
        return cur.fetchone()


class DrinkApp:
    def __init__(self, root):
        self.db = DrinkDataBase()
        self.root = root
        self.root.title("I love drink")
        self.create_widgets()

    def create_widgets(self):
        drink_frame = ttk.LabelFrame(self.root, text="Добавить напиток")
        drink_frame.pack(padx=10, pady=10, fill='x')

        tk.Label(drink_frame, text="Название напитка").grid(row=0, column=0, padx=5, pady=2)
        self.drink_name_entry = ttk.Entry(drink_frame)
        self.drink_name_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(drink_frame, text="Крепость (%)").grid(row=1, column=0, padx=5, pady=2)
        self.alcohol_content_entry = ttk.Entry(drink_frame)
        self.alcohol_content_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(drink_frame, text="Запас").grid(row=2, column=0, padx=5, pady=2)
        self.stock_entry = ttk.Entry(drink_frame)
        self.stock_entry.grid(row=2, column=1, padx=5, pady=2)

        tk.Button(drink_frame, text="Добавить напиток", command=self.add_drink).grid(row=3, columnspan=2, pady=5)

        cocktail_frame = ttk.LabelFrame(self.root, text="Добавить коктейль")
        cocktail_frame.pack(padx=10, pady=10, fill='x')

        tk.Label(cocktail_frame, text="Название коктейля").grid(row=0, column=0, padx=5, pady=2)
        self.cocktail_name_entry = ttk.Entry(cocktail_frame)
        self.cocktail_name_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(cocktail_frame, text="Ингредиенты через запятую").grid(row=1, column=0, padx=5, pady=2)
        self.ingredients_entry = ttk.Entry(cocktail_frame)
        self.ingredients_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(cocktail_frame, text="Цена").grid(row=2, column=0, padx=5, pady=2)
        self.price_entry = ttk.Entry(cocktail_frame)
        self.price_entry.grid(row=2, column=1, padx=5, pady=2)

        tk.Button(cocktail_frame, text="Добавить коктейль", command=self.add_cocktail).grid(row=3, columnspan=2, pady=5)

    def create_operation_widgets(self):
        sell_frame = ttk.LabelFrame(self.root, text="Продажа")
        sell_frame.pack(padx=10, pady=10, fill='x')

        tk.Label(sell_frame, text="Продукт").grid(row=0, column=0, padx=5, pady=2)
        self.sell_name_entry = ttk.Entry(sell_frame)
        self.sell_name_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(sell_frame, text="Количество").grid(row=1, column=0, padx=5, pady=2)
        self.sell_quantity_entry = ttk.Entry(sell_frame)
        self.sell_quantity_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Button(sell_frame, text="Продать напиток", command=self.sell_drink).grid(row=2, columnspan=2, pady=5)

        tk.Button(sell_frame, text="Продать коктейль", command=self.sell_cocktail).grid(row=3, columnspan=2, pady=5)

        restock_frame = ttk.LabelFrame(self.root, text="Пополнение запасов")
        restock_frame.pack(padx=10, pady=10, fill='x')

        tk.Label(restock_frame, text="Напиток").grid(row=0, column=0, padx=5, pady=2)
        self.restock_name_entry = ttk.Entry(restock_frame)
        self.restock_name_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(restock_frame, text="Количество").grid(row=1, column=0, padx=5, pady=2)
        self.restock_quantity_entry = ttk.Entry(restock_frame)
        self.restock_quantity_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Button(restock_frame, text="Пополнить запас", command=self.restock_drink).grid(row=2, columnspan=2, pady=5)

    def add_drink(self):
        name = self.drink_name_entry.get()
        alcohol_content = float(self.alcohol_content_entry.get())
        stock = int(self.stock_entry.get())
        drink = Drink(name, alcohol_content, stock)
        self.db.add_drink(drink)
        messagebox.showinfo("Успех!", "Напиток добавлен")
        self.drink_name_entry.delete(0, tk.END)
        self.alcohol_content_entry.delete(0, tk.END)
        self.stock_entry.delete(0, tk.END)

    def add_cocktail(self):
        name = self.cocktail_name_entry.get()
        ingredients = self.ingredients_entry.get()
        price = float(self.price_entry.get())
        cocktail = Cocktail(name, ingredients, price)
        self.db.add_cocktail(cocktail)
        messagebox.showinfo("Успех!", "Коктейль добавлен")
        self.cocktail_name_entry.delete(0, tk.END)
        self.ingredients_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)

    def sell_drink(self):
        name = self.sell_name_entry.get()
        quantity = int(self.sell_quantity_entry.get())

        drink = self.db.get_drink_by_name(name)
        if drink.stock >= quantity:
            new_stock = drink.stock - quantity
            self.db.update_drink_stock(name, new_stock)
            messagebox.showinfo("Успех", f"Продано {quantity} ед. Напитка '{name}'")
            self.sell_name_entry.delete(0, tk.END)
            self.sell_quantity_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка", f"Недостаточно запаса. Доступно: {drink.stock}")

    def sell_cocktail(self):
        name = self.sell_name_entry.get()
        quantity = int(self.sell_quantity_entry.get())

        cocktail_data = self.db.get_cocktail_by_name(name)
        ingredients_str = cocktail_data[2]
        ingredients_list = [ing.strip() for ing in ingredients_str.split(',')]

        can_sell = True
        for ing_name in ingredients_list:
            drink = self.db.get_drink_by_name(ing_name)
            if drink.stock < quantity:
                can_sell = False
                break

        if can_sell:
            for ing_name in ingredients_list:
                drink = self.db.get_drink_by_name(ing_name)
                new_stock = drink.stock - quantity
                self.db.update_drink_stock(ing_name, new_stock)

            messagebox.showinfo("Успех", f"Продано {quantity} ед. Коктейля '{name}'")
            self.sell_name_entry.delete(0, tk.END)
            self.sell_quantity_entry.delete(0, tk.END)

    def restock_drink(self):
        name = self.restock_name_entry.get()
        quantity = int(self.restock_quantity_entry.get())

        drink = self.db.get_drink_by_name(name)

        new_stock = drink.stock + quantity
        self.db.update_drink_stock(name, new_stock)

        messagebox.showinfo("Успех", f"Запас напитка '{name}' пополнен на {quantity} ед. Новый запас: {new_stock}")

        self.restock_name_entry.delete(0, tk.END)
        self.restock_quantity_entry.delete(0, tk.END)

if __name__ == '__main__':
    root = tk.Tk()
    app = DrinkApp(root)
    app.create_operation_widgets()
    root.mainloop()