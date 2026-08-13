from flask import Blueprint, jsonify, render_template, request

from app.database import get_db_connection
from app.services.order_services import create_order, OrderError


main = Blueprint("main", __name__)


@main.route("/")
def home():
    connection = get_db_connection()

    products = connection.execute("""
        SELECT id, name, price, stock
        FROM products
        ORDER BY id
    """).fetchall()

    connection.close()

    return render_template("index.html", products=products)


@main.route("/api/orders", methods=["POST"])
def place_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid request body."
        }), 400

    items = data.get("items")

    if not isinstance(items, list):
        return jsonify({
            "success": False,
            "error": "Items must be a list."
        }), 400

    try:

        result = create_order(items)

        return jsonify({
            "success": True,
            "message": "Order placed successfully.",
            "order": result
        }), 201

    except OrderError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:

        return jsonify({
            "success": False,
            "error": "An unexpected error occurred."
        }), 500