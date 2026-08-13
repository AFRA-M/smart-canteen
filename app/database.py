import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).parent.parent / "canteen.db"


def set_database_path(path):
    global DATABASE_PATH
    DATABASE_PATH = Path(path)


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            price REAL NOT NULL CHECK(price >= 0),
            stock INTEGER NOT NULL CHECK(stock >= 0)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total REAL NOT NULL CHECK(total >= 0),
            status TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            price REAL NOT NULL CHECK(price >= 0),

            FOREIGN KEY (order_id)
                REFERENCES orders(id),

            FOREIGN KEY (product_id)
                REFERENCES products(id)
        )
    """)

    connection.commit()
    connection.close()


def seed_products():
    connection = get_db_connection()

    products = [
        ("Veg Burger", 80, 10),
        ("Pizza", 120, 5),
        ("Sandwich", 60, 8),
        ("French Fries", 50, 15),
        ("Veg Wrap", 90, 7)
    ]

    for name, price, stock in products:
        connection.execute("""
            INSERT OR IGNORE INTO products (name, price, stock)
            VALUES (?, ?, ?)
        """, (name, price, stock))

    connection.commit()
    connection.close()