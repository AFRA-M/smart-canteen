# Smart Canteen – Design Document

## 1. Project Overview

### Project Name

Smart Canteen – Stock-Aware Food Ordering System

### Purpose

Smart Canteen is a Flask + SQLite web application that allows
customers to view available canteen products and place food orders
while enforcing stock and quantity restrictions.

The system validates orders before modifying the database, calculates
the order total, creates the order and order-item records, and reduces
product stock only after successful validation.

### Main Business Rules

The application currently enforces the following rules:

1. An order cannot be empty.
2. Product IDs must be valid integers.
3. Requested quantities must be integers.
4. Quantity must be greater than zero.
5. A customer cannot order more than 5 units of the same product in
   a single order.
6. Requested quantity cannot exceed available stock.
7. Orders are committed only after all items have passed validation.
8. Failed orders are rolled back.
9. Stock is reduced only after successful order creation.

---

# 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13.7 |
| Backend Framework | Flask 3.1.3 |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Testing Framework | pytest 9.1.1 |
| End-to-End Testing | Playwright |
| Development Environment | Visual Studio Code |
| Version Control | Git/GitHub |

---

# 3. System Architecture

The application follows a simple layered architecture.

```text
                    CUSTOMER
                       |
                       v
              +----------------+
              |  HTML / CSS /  |
              |   JavaScript   |
              +----------------+
                       |
                       | POST /api/orders
                       v
              +----------------+
              | Flask Routes   |
              |   routes.py    |
              +----------------+
                       |
                       v
              +----------------+
              | Order Service  |
              |order_services.py|
              +----------------+
                       |
                       v
              +----------------+
              | SQLite Database|
              +----------------+
                 /      |      \
                /       |       \
               v        v        v
          Products    Orders   Order Items