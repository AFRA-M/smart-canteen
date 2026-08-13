import pytest

from app.database import (
    get_db_connection,
    init_db,
    seed_products,
    set_database_path
)

from app.services.order_services import create_order


@pytest.fixture
def test_database(tmp_path):

    database_file = tmp_path / "test_canteen.db"

    set_database_path(database_file)

    init_db()
    seed_products()

    yield

    if database_file.exists():
        database_file.unlink()


def test_database_contains_products(test_database):

    connection = get_db_connection()

    products = connection.execute(
        "SELECT * FROM products"
    ).fetchall()

    connection.close()

    assert len(products) == 5


def test_create_valid_order(test_database):

    result = create_order([
        {
            "product_id": 1,
            "quantity": 2
        }
    ])

    assert result["status"] == "confirmed"
    assert result["total"] == 160
    assert result["order_id"] is not None

    connection = get_db_connection()

    product = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (1,)
    ).fetchone()

    connection.close()

    assert product["stock"] == 8


def test_empty_order_is_rejected(test_database):

    with pytest.raises(Exception, match="Order cannot be empty"):
        create_order([])


def test_nonexistent_product_is_rejected(test_database):

    with pytest.raises(Exception, match="does not exist"):
        create_order([
            {
                "product_id": 999,
                "quantity": 1
            }
        ])


def test_zero_quantity_is_rejected(test_database):

    with pytest.raises(Exception, match="greater than zero"):
        create_order([
            {
                "product_id": 1,
                "quantity": 0
            }
        ])


def test_negative_quantity_is_rejected(test_database):

    with pytest.raises(Exception, match="greater than zero"):
        create_order([
            {
                "product_id": 1,
                "quantity": -1
            }
        ])


def test_quantity_greater_than_stock_is_rejected(test_database):

    with pytest.raises(Exception, match="more than 5"):
        create_order([
            {
                "product_id": 1,
                "quantity": 11
            }
        ])


def test_failed_order_does_not_change_stock(test_database):

    connection = get_db_connection()

    before = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (1,)
    ).fetchone()

    connection.close()

    with pytest.raises(Exception, match="more than 5"):
        create_order([
            {
                "product_id": 1,
                "quantity": 11
            }
        ])

    connection = get_db_connection()

    after = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (1,)
    ).fetchone()

    connection.close()

    assert before["stock"] == 10
    assert after["stock"] == 10


def test_create_order_with_multiple_valid_items(test_database):

    result = create_order([
        {
            "product_id": 1,
            "quantity": 2
        },
        {
            "product_id": 2,
            "quantity": 3
        }
    ])

    assert result["status"] == "confirmed"
    assert result["total"] == 520

    connection = get_db_connection()

    burger = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (1,)
    ).fetchone()

    pizza = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (2,)
    ).fetchone()

    connection.close()

    assert burger["stock"] == 8
    assert pizza["stock"] == 2


def test_order_exactly_available_stock(test_database):

    result = create_order([
        {
            "product_id": 2,
            "quantity": 5
        }
    ])

    assert result["status"] == "confirmed"

    connection = get_db_connection()

    product = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (2,)
    ).fetchone()

    connection.close()

    assert product["stock"] == 0


def test_order_product_with_zero_stock_is_rejected(test_database):

    connection = get_db_connection()

    connection.execute(
        "UPDATE products SET stock = 0 WHERE id = ?",
        (1,)
    )

    connection.commit()
    connection.close()

    with pytest.raises(Exception, match="Not enough stock"):
        create_order([
            {
                "product_id": 1,
                "quantity": 1
            }
        ])


def test_mixed_valid_and_insufficient_stock_is_atomic(test_database):

    with pytest.raises(Exception, match="more than 5"):
        create_order([
            {
                "product_id": 1,
                "quantity": 2
            },
            {
                "product_id": 2,
                "quantity": 6
            }
        ])

    connection = get_db_connection()

    burger = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (1,)
    ).fetchone()

    pizza = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (2,)
    ).fetchone()

    connection.close()

    assert burger["stock"] == 10
    assert pizza["stock"] == 5


def test_non_integer_quantity_is_rejected(test_database):

    with pytest.raises(Exception, match="Quantity must be an integer"):
        create_order([
            {
                "product_id": 1,
                "quantity": "2"
            }
        ])


def test_quantity_above_max_is_rejected(test_database):

    with pytest.raises(Exception, match="more than 5"):
        create_order([
            {
                "product_id": 1,
                "quantity": 6
            }
        ])

def test_quantity_exactly_five_is_allowed(test_database):

    result = create_order([
        {
            "product_id": 1,
            "quantity": 5
        }
    ])

    assert result["status"] == "confirmed"
    assert result["total"] == 400

    connection = get_db_connection()

    product = connection.execute(
        "SELECT stock FROM products WHERE id = ?",
        (1,)
    ).fetchone()

    connection.close()

    assert product["stock"] == 5    

def test_failed_order_does_not_create_order(test_database):

    with pytest.raises(
        Exception,
        match="more than 5"
    ):
        create_order([
            {
                "product_id": 1,
                "quantity": 11
            }
        ])

    connection = get_db_connection()

    orders = connection.execute(
        "SELECT * FROM orders"
    ).fetchall()

    order_items = connection.execute(
        "SELECT * FROM order_items"
    ).fetchall()

    connection.close()

    assert len(orders) == 0
    assert len(order_items) == 0

def test_max_quantity_failure_does_not_create_order(test_database):

    with pytest.raises(
        Exception,
        match="more than 5"
    ):
        create_order([
            {
                "product_id": 1,
                "quantity": 6
            }
        ])

    connection = get_db_connection()

    orders = connection.execute(
        "SELECT * FROM orders"
    ).fetchall()

    order_items = connection.execute(
        "SELECT * FROM order_items"
    ).fetchall()

    connection.close()

    assert len(orders) == 0
    assert len(order_items) == 0          