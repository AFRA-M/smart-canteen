import threading
import time

import pytest
from werkzeug.serving import make_server

from app import create_app
from app.database import set_database_path


@pytest.fixture
def live_server(tmp_path):

    database_file = tmp_path / "test_e2e.db"

    set_database_path(database_file)

    app = create_app()
    app.config["TESTING"] = True

    server = make_server(
        "127.0.0.1",
        5001,
        app
    )

    thread = threading.Thread(
        target=server.serve_forever
    )

    thread.daemon = True
    thread.start()

    time.sleep(0.5)

    yield "http://127.0.0.1:5001"

    server.shutdown()
    thread.join()

    if database_file.exists():
        database_file.unlink()


def test_customer_can_place_order_through_browser(
    page,
    live_server
):

    page.goto(live_server)

    # Verify the menu is displayed
    assert page.locator("h1").inner_text() == "Smart Canteen"

    # Find the first product
    first_product = page.locator(".product-card").first

    # Verify initial quantity
    quantity = first_product.locator(".quantity")

    assert quantity.inner_text() == "0"

    # Select 2 units
    increase_button = first_product.locator(
        ".increase-btn"
    )

    increase_button.click()
    increase_button.click()

    # Verify selected quantity
    assert quantity.inner_text() == "2"

    # Place the order
    page.locator("#place-order-btn").click()

    # Wait for the order request and page reload
    page.wait_for_timeout(500)
    page.wait_for_load_state("load")

    # Stock should decrease from 10 to 8
    first_product = page.locator(".product-card").first

    stock = first_product.locator(".stock")

    assert "Available: 8" in stock.inner_text()