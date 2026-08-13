# 🍽️ Smart Canteen

### Stock-Aware Food Ordering System

Smart Canteen is a Flask + SQLite web application designed for
stock-aware food ordering in a canteen environment.

The system allows customers to view available products, select
quantities, and place orders while automatically validating stock,
quantity limits, and order data.

---

## ✨ Features

- View available canteen products
- Display product prices and stock
- Select product quantities
- Place food orders
- Automatic order-total calculation
- Stock-aware ordering
- Maximum 5 units per product per order
- Backend validation
- Transaction rollback for failed orders
- SQLite database persistence
- REST-style order API
- Automated pytest test suite
- API-level testing
- Playwright browser testing
- AI-assisted development workflow

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13.7 | Backend programming |
| Flask 3.1.3 | Web framework |
| SQLite | Database |
| HTML/CSS/JavaScript | Frontend |
| pytest 9.1.1 | Automated testing |
| Playwright | End-to-end browser testing |
| Visual Studio Code | Development environment |

---

## 🏗️ Architecture

```text
                  Customer
                     |
                     v
              HTML / CSS / JS
                     |
                     v
               Flask Routes
                     |
                     v
              Order Service
                     |
                     v
                 SQLite
              /     |     \
             v      v      v
        Products  Orders  Order Items