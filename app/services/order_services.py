from app.database import get_db_connection


class OrderError(Exception):
    """Raised when an order cannot be processed."""
    pass


def create_order(items):

    if not items:
        raise OrderError("Order cannot be empty.")

    connection = get_db_connection()

    try:

        total = 0
        validated_items = []
        MAX_PER_PRODUCT = 5

        # Validate every item before changing the database
        for item in items:

            product_id = item.get("product_id")
            quantity = item.get("quantity")

            if not isinstance(product_id, int):
                raise OrderError("Invalid product ID.")

            if not isinstance(quantity, int):
                raise OrderError("Quantity must be an integer.")

            if quantity <= 0:
                raise OrderError(
                    "Quantity must be greater than zero."
                )

            if quantity > MAX_PER_PRODUCT:
                raise OrderError(
                    f"Cannot order more than {MAX_PER_PRODUCT} units of a product."
                )

            product = connection.execute(
                """
                SELECT id, name, price, stock
                FROM products
                WHERE id = ?
                """,
                (product_id,)
            ).fetchone()

            if product is None:
                raise OrderError(
                    f"Product with ID {product_id} does not exist."
                )

            if quantity > product["stock"]:
                raise OrderError(
                    f"Not enough stock for {product['name']}."
                )

            item_total = product["price"] * quantity
            total += item_total

            validated_items.append(
                (product, quantity)
            )

        # Create the order
        cursor = connection.execute(
            """
            INSERT INTO orders (total, status)
            VALUES (?, ?)
            """,
            (total, "confirmed")
        )

        order_id = cursor.lastrowid

        # Add order items and reduce stock
        for product, quantity in validated_items:

            connection.execute(
                """
                INSERT INTO order_items
                (order_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
                """,
                (
                    order_id,
                    product["id"],
                    quantity,
                    product["price"]
                )
            )

            connection.execute(
                """
                UPDATE products
                SET stock = stock - ?
                WHERE id = ?
                """,
                (quantity, product["id"])
            )

        connection.commit()

        return {
            "order_id": order_id,
            "total": total,
            "status": "confirmed"
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()