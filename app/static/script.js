document.addEventListener("DOMContentLoaded", () => {

    const productCards = document.querySelectorAll(".product-card");
    const placeOrderButton = document.getElementById("place-order-btn");

    // Store the selected quantity for each product
    const quantities = {};

    productCards.forEach(card => {

        const productId = parseInt(card.dataset.productId);
        const stock = parseInt(card.dataset.stock);

        const increaseButton = card.querySelector(".increase-btn");
        const decreaseButton = card.querySelector(".decrease-btn");
        const quantityDisplay = card.querySelector(".quantity");

        quantities[productId] = 0;

        increaseButton.addEventListener("click", () => {

            if (quantities[productId] < stock) {
                quantities[productId]++;
                quantityDisplay.textContent = quantities[productId];
            }

        });

        decreaseButton.addEventListener("click", () => {

            if (quantities[productId] > 0) {
                quantities[productId]--;
                quantityDisplay.textContent = quantities[productId];
            }

        });

    });


    placeOrderButton.addEventListener("click", async () => {

        // Convert selected quantities into order items
        const items = Object.entries(quantities)
            .filter(([productId, quantity]) => quantity > 0)
            .map(([productId, quantity]) => ({
                product_id: Number(productId),
                quantity: quantity
            }));


        // Prevent empty orders
        if (items.length === 0) {
            alert("Please select at least one item.");
            return;
        }


        try {

            placeOrderButton.disabled = true;
            placeOrderButton.textContent = "Placing Order...";


            const response = await fetch("/api/orders", {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    items: items
                })
            });


            const result = await response.json();


            if (response.ok && result.success) {

                alert(
                    `Order #${result.order.order_id} placed successfully!\n` +
                    `Total: ₹${result.order.total.toFixed(2)}`
                );

                // Reload page so updated stock is displayed
                window.location.reload();

            } else {

                alert(`Order failed: ${result.error}`);

            }

        } catch (error) {

            console.error("Order error:", error);

            alert(
                "Unable to place the order. " +
                "Please try again."
            );

        } finally {

            placeOrderButton.disabled = false;
            placeOrderButton.textContent = "Place Order";

        }

    });

});