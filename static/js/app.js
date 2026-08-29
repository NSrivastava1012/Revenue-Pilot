let cart = [];


function addToCart(id, name, price) {

    const existing = cart.find(item => item.id === id);

    if (existing) {

        existing.quantity++;

    } else {

        cart.push({
            id: id,
            name: name,
            price: price,
            quantity: 1
        });

    }

    updateCart();

    alert(`${name} added to cart!`);
}


function removeFromCart(id) {

    cart = cart.filter(item => item.id !== id);

    updateCart();
}


function updateCart() {

    const cartItems = document.getElementById("cart-items");

    const cartCount = document.getElementById("cart-count");

    const cartTotal = document.getElementById("cart-total");


    const totalQuantity = cart.reduce(
        (sum, item) => sum + item.quantity,
        0
    );


    const totalPrice = cart.reduce(
        (sum, item) => sum + (item.price * item.quantity),
        0
    );


    cartCount.textContent = totalQuantity;

    cartTotal.textContent =
        "₹" + totalPrice.toLocaleString("en-IN");


    if (cart.length === 0) {

        cartItems.innerHTML = `
            <div class="empty-cart">

                🛒

                <h3>Your cart is empty</h3>

                <p>Add a product to get started.</p>

            </div>
        `;

        return;
    }


    cartItems.innerHTML = cart.map(item => `

        <div class="cart-item">

            <div class="cart-item-info">

                <strong>
                    ${item.name}
                </strong>

                <span>
                    ₹${item.price.toLocaleString("en-IN")}
                    × ${item.quantity}
                </span>

            </div>

            <button
                class="remove-button"
                onclick="removeFromCart(${item.id})">

                Remove

            </button>

        </div>

    `).join("");
}


function scrollToCart() {

    document
        .getElementById("cart")
        .scrollIntoView({
            behavior: "smooth"
        });

}


async function sendMessage() {

    const input =
        document.getElementById("user-message");

    const response =
        document.getElementById("chat-response");


    const message = input.value.trim();


    if (!message) {
        return;
    }


    // Show loading state

    response.innerHTML = `

        <div class="chat-message">

            <div class="message-avatar">
                🤖
            </div>

            <div class="message-content">

                <p>
                    Thinking...
                </p>

            </div>

        </div>

    `;


    input.value = "";


    try {

        const result = await fetch(
            "/chat",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message
                })
            }
        );


        const data = await result.json();


        if (!data.success) {

            response.innerHTML = `

                <div class="chat-message">

                    <div class="message-avatar">
                        ⚠️
                    </div>

                    <div class="message-content">

                        <p>
                            ${data.message}
                        </p>

                    </div>

                </div>

            `;

            return;
        }


        response.innerHTML = `

            <div class="chat-message">

                <div class="message-avatar">
                    🤖
                </div>

                <div class="message-content">

                    <p>
                        ${data.response}
                    </p>

                </div>

            </div>

        `;


    } catch (error) {

        console.error(error);


        response.innerHTML = `

            <div class="chat-message">

                <div class="message-avatar">
                    ⚠️
                </div>

                <div class="message-content">

                    <p>
                        Something went wrong.
                        Please try again.
                    </p>

                </div>

            </div>

        `;
    }
}