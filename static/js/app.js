let cart = [];


/* =====================================================
   MANUAL CART
===================================================== */

async function addToCart(id, name, price) {

    try {

        const response = await fetch("/cart/add", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                product_id: id,
                quantity: 1
            })
        });

        const data = await response.json();

        if (!data.success) {

            alert(
                data.message ||
                "Unable to add product to cart."
            );

            return;
        }

        // Update navbar/cart preview immediately
        updateServerCartUI(
            data.cart_count || 0,
            data.cart_total || 0,
            data.cart_items || []
        );

        // Keep local cart synchronized
        const existing = cart.find(
            item => item.id === id
        );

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

        // Small confirmation
        showCartMessage(
            `${name} added to your cart`
        );

    } catch (error) {

        console.error(
            "Add to cart error:",
            error
        );

        alert(
            "Something went wrong while adding the product."
        );
    }
}

function showCartMessage(message) {

    const existing =
        document.getElementById("cart-toast");

    if (existing) {
        existing.remove();
    }

    const toast =
        document.createElement("div");

    toast.id = "cart-toast";

    toast.textContent = "✓ " + message;

    toast.style.position = "fixed";
    toast.style.bottom = "25px";
    toast.style.right = "25px";
    toast.style.zIndex = "9999";
    toast.style.padding = "13px 18px";
    toast.style.borderRadius = "12px";
    toast.style.background = "#15171c";
    toast.style.color = "#ffffff";
    toast.style.fontSize = "14px";
    toast.style.fontWeight = "600";
    toast.style.boxShadow =
        "0 10px 30px rgba(0,0,0,0.18)";

    document.body.appendChild(toast);

    setTimeout(() => {

        toast.style.opacity = "0";
        toast.style.transition =
            "opacity 0.3s ease";

        setTimeout(() => {
            toast.remove();
        }, 300);

    }, 1800);
}


/* =====================================================
   LOCAL CART UI
===================================================== */

function updateCart() {

    const cartItems =
        document.getElementById("cart-items");

    const cartTotal =
        document.getElementById("cart-total");

    if (!cartItems || !cartTotal) {
        return;
    }

    if (cart.length === 0) {

        cartItems.innerHTML = `
            <p class="empty-cart">
                Your cart is empty.
            </p>
        `;

        cartTotal.textContent = "₹0";
        return;
    }

    let total = 0;

    cartItems.innerHTML = "";

    cart.forEach(item => {

        const subtotal =
            item.price * item.quantity;

        total += subtotal;

        const div =
            document.createElement("div");

        div.className = "cart-item";

        div.innerHTML = `
            <div>
                <strong>${escapeHtml(item.name)}</strong>
                <span>
                    ${item.quantity} × ₹${item.price}
                </span>
            </div>

            <button
                onclick="removeFromCart(${item.id})">
                Remove
            </button>
        `;

        cartItems.appendChild(div);
    });

    cartTotal.textContent =
        `₹${total.toLocaleString("en-IN")}`;
}


/* =====================================================
   UPDATE SERVER-BACKED CART UI
===================================================== */

/* =====================================================
   UPDATE SERVER-BACKED CART UI
===================================================== */

function updateServerCartUI(cartCount, cartTotal, cartItems) {

    const count = Number(cartCount || 0);
    const total = Number(cartTotal || 0);

    // --------------------------------------------------------
    // NAVBAR CART COUNT
    // --------------------------------------------------------

    const navCartCount = document.querySelector(
        ".nav-cart-count, #cart-count"
    );

    if (navCartCount) {
        navCartCount.textContent = count;
        navCartCount.style.display = "inline-flex";
    }

    // --------------------------------------------------------
    // NAVBAR CART TEXT
    // --------------------------------------------------------

    const navCartText = document.querySelector(
        ".nav-cart-text, #nav-cart-text"
    );

    if (navCartText) {
        navCartText.textContent =
            count === 1
                ? "Cart (1)"
                : `Cart (${count})`;
    }

    // --------------------------------------------------------
    // HOMEPAGE CART TOTAL
    // --------------------------------------------------------

    const cartTotalElement =
        document.getElementById("cart-total");

    if (cartTotalElement) {

        cartTotalElement.textContent =
            `₹${total.toLocaleString("en-IN")}`;
    }

    // --------------------------------------------------------
    // HOMEPAGE CART ITEMS
    // --------------------------------------------------------

    const cartItemsElement =
        document.getElementById("cart-items");

    if (cartItemsElement) {

        if (!cartItems || cartItems.length === 0) {

            cartItemsElement.innerHTML = `
                <div class="rp-empty-cart">
                    <div class="rp-empty-cart-icon">🛒</div>

                    <div>
                        <strong>Your cart is empty</strong>
                        <p>Add something to get started.</p>
                    </div>
                </div>
            `;

        } else {

            cartItemsElement.innerHTML =
                cartItems.map(item => {

                    const itemPrice =
                        Number(item.price || 0);

                    const itemSubtotal =
                        Number(
                            item.subtotal ||
                            itemPrice * item.quantity
                        );

                    return `
                        <div class="rp-cart-item">

                            <div class="rp-cart-item-info">

                                <strong>
                                    ${escapeHtml(item.name)}
                                </strong>

                                <span>
                                    ${item.quantity}
                                    ×
                                    ₹${itemPrice.toLocaleString("en-IN")}
                                </span>

                            </div>

                            <strong>
                                ₹${itemSubtotal.toLocaleString("en-IN")}
                            </strong>

                        </div>
                    `;

                }).join("");
        }
    }

    // --------------------------------------------------------
    // CART SUMMARY TEXT
    // --------------------------------------------------------

    const cartCountText =
        document.querySelector(
            ".rp-cart-count-text"
        );

    if (cartCountText) {

        cartCountText.textContent =
            count === 0
                ? "Your cart is empty"
                : count === 1
                    ? "1 item waiting for checkout"
                    : `${count} items waiting for checkout`;
    }

    // --------------------------------------------------------
    // CHECKOUT BUTTON
    // --------------------------------------------------------

    const checkoutButton =
        document.querySelector(
            ".rp-checkout-button"
        );

    if (checkoutButton) {

        if (count === 0) {

            checkoutButton.classList.add(
                "disabled"
            );

            checkoutButton.setAttribute(
                "aria-disabled",
                "true"
            );

        } else {

            checkoutButton.classList.remove(
                "disabled"
            );

            checkoutButton.removeAttribute(
                "aria-disabled"
            );
        }
    }
}

/* =====================================================
   AI CHAT
===================================================== */

async function sendMessage() {

    const input =
        document.getElementById("user-message");

    const response =
        document.getElementById("chat-response");

    const message =
        input.value.trim();

    if (!message) {
        return;
    }


    /* ---------------------------------------------
       SHOW USER MESSAGE
    --------------------------------------------- */

    response.innerHTML += `
        <div class="user-message">
            ${escapeHtml(message)}
        </div>
    `;


    /* ---------------------------------------------
       SHOW THINKING MESSAGE
    --------------------------------------------- */

    const thinkingId =
        "thinking-" + Date.now();

    response.innerHTML += `
        <div
            id="${thinkingId}"
            class="ai-message"
        >
            🤖 Thinking...
        </div>
    `;

    input.value = "";


    scrollChatToBottom();


    try {

        const result =
            await fetch("/chat", {

                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    message: message
                })
            });


        const data =
            await result.json();


        /* -----------------------------------------
           REMOVE THINKING MESSAGE
        ----------------------------------------- */

        const thinkingElement =
            document.getElementById(
                thinkingId
            );

        if (thinkingElement) {
            thinkingElement.remove();
        }


        /* -----------------------------------------
           ERROR
        ----------------------------------------- */

        if (!data.success) {

            response.innerHTML += `
                <div class="ai-message error">
                    ❌ ${
                        escapeHtml(
                            data.message ||
                            "Something went wrong."
                        )
                    }
                </div>
            `;

            scrollChatToBottom();

            return;
        }


        /* -----------------------------------------
           AI RESPONSE
        ----------------------------------------- */

        const aiResponse =
            data.response ||
            data.message ||
            "Done!";


        response.innerHTML += `
            <div class="ai-message">
                🤖 ${formatAIResponse(aiResponse)}
            </div>
        `;


        /* -----------------------------------------
           IMPORTANT:
           UPDATE CART WITHOUT REFRESHING PAGE
        ----------------------------------------- */

        updateServerCartUI(

            data.cart_count || 0,

            data.cart_total || 0,

            data.cart_items || []

        );


        scrollChatToBottom();


    } catch (error) {

        console.error(
            "Chat error:",
            error
        );


        const thinkingElement =
            document.getElementById(
                thinkingId
            );

        if (thinkingElement) {
            thinkingElement.remove();
        }


        response.innerHTML += `
            <div class="ai-message error">
                ❌ Unable to connect to the AI assistant.
                Please try again.
            </div>
        `;

        scrollChatToBottom();
    }
}


/* =====================================================
   AI RESPONSE FORMATTING
===================================================== */

function formatAIResponse(text) {

    return escapeHtml(text)
        .replace(/\n/g, "<br>");
}


/* =====================================================
   HTML SAFETY
===================================================== */

function escapeHtml(text) {

    const div =
        document.createElement("div");

    div.textContent =
        text ?? "";

    return div.innerHTML;
}


/* =====================================================
   CHAT SCROLL
===================================================== */

function scrollChatToBottom() {

    const response =
        document.getElementById(
            "chat-response"
        );

    if (!response) {
        return;
    }

    response.scrollTop =
        response.scrollHeight;
}


/* =====================================================
   ENTER KEY SUPPORT
===================================================== */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        const input =
            document.getElementById(
                "user-message"
            );

        if (!input) {
            return;
        }

        input.addEventListener(
            "keydown",
            function (event) {

                if (
                    event.key === "Enter" &&
                    !event.shiftKey
                ) {

                    event.preventDefault();

                    sendMessage();
                }
            }
        );
    }
);