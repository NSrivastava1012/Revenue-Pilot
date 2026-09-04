import os
import re
import json
import requests

from flask import session
from models.product import Product


# ============================================================
# OLLAMA CONFIGURATION
# ============================================================

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:3b"
)


# ============================================================
# STOP WORDS
# ============================================================

STOP_WORDS = {
    "i",
    "need",
    "want",
    "looking",
    "for",
    "a",
    "an",
    "the",
    "some",
    "please",
    "show",
    "me",
    "find",
    "search",
    "get",
    "give",
    "under",
    "below",
    "less",
    "than",
    "within",
    "around",
    "price",
    "priced",
    "cost",
    "rupees",
    "rs",
    "inr",
    "₹",
    "add",
    "buy",
    "purchase",
    "product",
    "products",
    "item",
    "items",
    "to",
    "cart",
}


# ============================================================
# PRICE EXTRACTION
# ============================================================

def extract_max_price(text):
    """
    Extract maximum price from messages such as:

    running shoes under ₹4000
    shoes below 3000
    products less than Rs 2500
    under INR 5000
    """

    if not text:
        return None

    patterns = [
        r"(?:under|below|less than|within|upto|up to|max(?:imum)?)\s*"
        r"(?:₹|rs\.?|inr)?\s*([\d,]+)",

        r"(?:₹|rs\.?|inr)\s*([\d,]+)\s*"
        r"(?:or less|maximum|max)?",

        r"\b([\d,]+)\s*(?:rupees|rs|inr)\b"
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text.lower(),
            re.IGNORECASE
        )

        if match:
            try:
                return float(
                    match.group(1).replace(",", "")
                )
            except ValueError:
                pass

    return None


# ============================================================
# QUANTITY EXTRACTION
# ============================================================

def extract_quantity(text):
    """
    Extract quantity from messages.

    Examples:
        Add 2 shoes -> 2
        I need 3 bottles -> 3
        Buy two shirts -> 2
    """

    if not text:
        return 1

    match = re.search(
        r"\b(\d+)\b",
        text
    )

    if match:
        try:
            quantity = int(match.group(1))

            if quantity > 0:
                return quantity

        except ValueError:
            pass

    word_numbers = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
    }

    lower_text = text.lower()

    for word, number in word_numbers.items():
        if re.search(rf"\b{word}\b", lower_text):
            return number

    return 1


# ============================================================
# PRODUCT SEARCH HELPERS
# ============================================================

def normalize_text(text):
    if not text:
        return ""

    text = text.lower()

    text = re.sub(
        r"[₹$€£]",
        " ",
        text
    )

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    return re.sub(
        r"\s+",
        " ",
        text
    ).strip()


def get_meaningful_words(text):
    """
    Removes conversational words and price-related words
    before matching products.
    """

    normalized = normalize_text(text)

    words = normalized.split()

    meaningful = []

    for word in words:

        if word in STOP_WORDS:
            continue

        if word.isdigit():
            continue

        meaningful.append(word)

    return meaningful


def product_matches_query(product, query):
    """
    Check whether a product is relevant to a query.
    """

    words = get_meaningful_words(query)

    if not words:
        return True

    product_text = " ".join([
        str(product.name or ""),
        str(product.description or ""),
        str(product.category or ""),
        str(product.tags or "")
    ])

    product_text = normalize_text(product_text)

    matched = 0

    for word in words:

        if word in product_text:
            matched += 1
            continue

        # Basic synonyms
        synonyms = {
            "shoe": ["shoes", "footwear"],
            "shoes": ["shoe", "footwear"],
            "shirt": ["shirts", "tshirt", "tshirts"],
            "shirts": ["shirt", "tshirt", "tshirts"],
            "tshirt": ["shirt", "shirts"],
            "glove": ["gloves"],
            "gloves": ["glove"],
            "sock": ["socks"],
            "socks": ["sock"],
            "bottle": ["bottles", "water"],
            "watch": ["smartwatch"],
            "smartwatch": ["watch"],
            "fitness": ["gym", "training"],
            "gym": ["fitness", "training"],
            "running": ["run"],
        }

        found = False

        for synonym in synonyms.get(word, []):
            if synonym in product_text:
                found = True
                break

        if found:
            matched += 1

    # At least one meaningful term must match
    return matched > 0


def search_products(query, max_price=None):
    """
    Search products directly from database.

    This function is independent of services.tools.search_catalog
    and acts as a reliable fallback.
    """

    products = Product.query.filter(
        Product.stock > 0
    ).all()

    if max_price is not None:
        products = [
            p for p in products
            if float(p.price) <= float(max_price)
        ]

    scored_products = []

    query_words = get_meaningful_words(query)

    for product in products:

        product_text = normalize_text(
            " ".join([
                str(product.name or ""),
                str(product.description or ""),
                str(product.category or ""),
                str(product.tags or "")
            ])
        )

        score = 0

        for word in query_words:

            if word in normalize_text(product.name or ""):
                score += 5

            elif word in product_text:
                score += 2

        if score > 0:
            scored_products.append(
                (score, product)
            )

    scored_products.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return [
        product
        for _, product in scored_products
    ]


# ============================================================
# CATALOG TEXT
# ============================================================

def get_catalog_text():
    products = Product.query.filter(
        Product.stock > 0
    ).all()

    if not products:
        return "No products are currently available."

    lines = []

    for product in products:

        lines.append(
            f"ID: {product.id} | "
            f"Name: {product.name} | "
            f"Category: {product.category} | "
            f"Price: ₹{product.price} | "
            f"Stock: {product.stock} | "
            f"Description: {product.description} | "
            f"Tags: {product.tags}"
        )

    return "\n".join(lines)


# ============================================================
# OLLAMA
# ============================================================

def ask_ollama(prompt):
    """
    Send prompt to local Ollama instance.
    """

    try:

        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2
                }
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        return data.get(
            "response",
            ""
        ).strip()

    except Exception as e:

        print(
            "Ollama error:",
            str(e)
        )

        return ""


# ============================================================
# PRODUCT LOOKUP
# ============================================================

def get_product_by_id(product_id):

    try:
        product_id = int(product_id)
    except (TypeError, ValueError):
        return None

    return Product.query.get(
        product_id
    )


def find_requested_product(user_message):
    """
    Try to find an exact product from the user's message.
    """

    if not user_message:
        return None

    message = normalize_text(
        user_message
    )

    products = Product.query.filter(
        Product.stock > 0
    ).all()

    # --------------------------------------------------------
    # Exact product-name match
    # --------------------------------------------------------

    for product in products:

        product_name = normalize_text(
            product.name
        )

        if product_name in message:
            return product

    # --------------------------------------------------------
    # Strong word match
    # --------------------------------------------------------

    best_product = None
    best_score = 0

    message_words = set(
        get_meaningful_words(
            user_message
        )
    )

    for product in products:

        product_words = set(
            get_meaningful_words(
                product.name
            )
        )

        if not product_words:
            continue

        common_words = (
            message_words &
            product_words
        )

        score = len(common_words)

        if score > best_score:
            best_score = score
            best_product = product

    if best_score >= 1:
        return best_product

    return None


# ============================================================
# REMEMBER LAST SEARCH RESULTS
# ============================================================

def remember_search_results(products):
    """
    Store the latest search result IDs in the Flask session.

    This enables:

        Add the first one
        Add the second one
        Buy the third one
    """

    try:

        session["last_search_product_ids"] = [
            product.id
            for product in products
        ]

        session.modified = True

    except Exception as e:

        print(
            "Could not save search results:",
            str(e)
        )


def get_last_search_product(position):
    """
    Get product from the previous search.

    position is 1-based.
    """

    try:

        product_ids = session.get(
            "last_search_product_ids",
            []
        )

        if not product_ids:
            return None

        index = position - 1

        if index < 0 or index >= len(product_ids):
            return None

        product_id = product_ids[index]

        return get_product_by_id(
            product_id
        )

    except Exception as e:

        print(
            "Could not retrieve previous search:",
            str(e)
        )

        return None


def extract_product_position(text):
    """
    Detect:

        first
        second
        third
        1st
        2nd
        3rd
        first one
        second product
    """

    if not text:
        return None

    lower = text.lower()

    patterns = [
        (r"\bfirst\b", 1),
        (r"\b1st\b", 1),

        (r"\bsecond\b", 2),
        (r"\b2nd\b", 2),

        (r"\bthird\b", 3),
        (r"\b3rd\b", 3),

        (r"\bfourth\b", 4),
        (r"\b4th\b", 4),

        (r"\bfifth\b", 5),
        (r"\b5th\b", 5),
    ]

    for pattern, position in patterns:

        if re.search(pattern, lower):
            return position

    # Handle "number 2"
    match = re.search(
        r"\bnumber\s+([1-9])\b",
        lower
    )

    if match:
        return int(
            match.group(1)
        )

    return None


# ============================================================
# INTENT DETECTION
# ============================================================

def is_view_cart_intent(message):

    message = message.lower()

    patterns = [
        "view cart",
        "show cart",
        "my cart",
        "what's in my cart",
        "whats in my cart",
        "what is in my cart",
        "cart",
        "show my items",
    ]

    return any(
        phrase in message
        for phrase in patterns
    )


def is_remove_intent(message):

    message = message.lower()

    patterns = [
        "remove",
        "delete from cart",
        "remove from cart",
        "take out of cart",
    ]

    return any(
        phrase in message
        for phrase in patterns
    )


def is_add_intent(message):

    message = message.lower()

    patterns = [
        "add",
        "buy",
        "purchase",
        "get",
        "put in cart",
    ]

    return any(
        phrase in message
        for phrase in patterns
    )


def is_search_intent(message):

    message = message.lower()

    patterns = [
        "find",
        "search",
        "looking for",
        "show me",
        "i need",
        "i want",
        "recommend",
        "recommendation",
    ]

    return any(
        phrase in message
        for phrase in patterns
    )


def is_cross_sell_confirmation(message):

    message = message.lower().strip()

    confirmations = [
        "yes",
        "yeah",
        "yep",
        "sure",
        "okay",
        "ok",
        "go ahead",
        "add it",
        "add them",
        "please add it",
        "please add them",
    ]

    return message in confirmations


# ============================================================
# CURRENCY CLEANUP
# ============================================================

def normalize_currency(response):
    """
    Prevent the AI from returning USD-style prices.

    Converts examples like:

        $799
        USD 799
        799 dollars

    into:

        ₹799
    """

    if not response:
        return response

    # $799
    response = re.sub(
        r"\$\s*([\d,]+(?:\.\d+)?)",
        r"₹\1",
        response
    )

    # USD 799
    response = re.sub(
        r"\bUSD\s*([\d,]+(?:\.\d+)?)",
        r"₹\1",
        response,
        flags=re.IGNORECASE
    )

    # 799 dollars
    response = re.sub(
        r"\b([\d,]+(?:\.\d+)?)\s*dollars?\b",
        r"₹\1",
        response,
        flags=re.IGNORECASE
    )

    return response


# ============================================================
# DETERMINISTIC RESPONSE HELPERS
# ============================================================

def format_add_response(product, quantity):

    if quantity == 1:

        return (
            f"✅ {product.name} has been added "
            f"to your cart successfully!"
        )

    return (
        f"✅ {quantity} × {product.name} has been "
        f"added to your cart successfully!"
    )


def format_remove_response(product):

    return (
        f"🗑️ {product.name} has been removed "
        f"from your cart."
    )


def format_search_response(products, max_price=None):

    if not products:
        if max_price is not None:

            return (
                f"Sorry, I couldn't find any "
                f"matching products under ₹{int(max_price):,}."
            )

        return (
            "Sorry, I couldn't find any "
            "matching products in our catalog."
        )

    lines = []

    if max_price is not None:

        lines.append(
            f"Here are the products I found under "
            f"₹{int(max_price):,}:"
        )

    else:

        lines.append(
            "Here are the products I found:"
        )

    for index, product in enumerate(
        products[:5],
        start=1
    ):

        lines.append(
            f"{index}. **{product.name}** — "
            f"₹{int(product.price):,}"
        )

    if len(products) > 1:

        lines.append(
            "\nYou can say **“add the first one”**, "
            "**“add the second one”**, etc."
        )

    return "\n".join(lines)


def format_cart_response(cart):

    if not cart.get("items"):

        return (
            "🛒 Your cart is currently empty."
        )

    lines = [
        "🛒 **Your Cart**"
    ]

    for item in cart["items"]:

        lines.append(
            f"• {item['quantity']} × "
            f"{item['name']} — "
            f"₹{int(item['subtotal']):,}"
        )

    lines.append(
        f"\n**Total: ₹{int(cart['total']):,}**"
    )

    return "\n".join(lines)


# ============================================================
# MAIN AGENT
# ============================================================

def run_agent(user_message, user_id=1):

    from services.tools import (
        search_catalog,
        get_product_details,
        add_to_cart,
        view_cart,
        remove_from_cart,
        get_cross_sell_recommendations,
    )

    message = (
        user_message or ""
    ).strip()

    if not message:

        return {
            "success": False,
            "message": "Please enter a message."
        }

    # --------------------------------------------------------
    # DEMO USER
    # --------------------------------------------------------

    user_id = user_id or 1

    # --------------------------------------------------------
    # CROSS-SELL CONFIRMATION
    # --------------------------------------------------------

    pending_cross_sell = session.get(
        "pending_cross_sell"
    )

    if (
        pending_cross_sell
        and is_cross_sell_confirmation(message)
    ):

        product_id = pending_cross_sell.get(
            "product_id"
        )

        product = get_product_by_id(
            product_id
        )

        if product:

            result = add_to_cart(
                user_id,
                product.id,
                1
            )

            if result.get("success"):

                session.pop(
                    "pending_cross_sell",
                    None
                )

                return {
                    "success": True,
                    "response": format_add_response(
                        product,
                        1
                    )
                }

        session.pop(
            "pending_cross_sell",
            None
        )

    # ========================================================
    # IMPORTANT:
    # ADD / REMOVE MUST BE CHECKED BEFORE VIEW CART
    # ========================================================

    # --------------------------------------------------------
    # ADD FROM PREVIOUS SEARCH
    # --------------------------------------------------------

    if is_add_intent(message):

        position = extract_product_position(
            message
        )

        if position is not None:

            product = get_last_search_product(
                position
            )

            if product:

                quantity = extract_quantity(
                    message
                )

                # "Add first one" contains no quantity.
                # extract_quantity() may interpret "first"
                # differently in some cases, so make sure
                # the position itself is never treated as
                # the quantity.
                if quantity == position:
                    quantity = 1

                result = add_to_cart(
                    user_id,
                    product.id,
                    quantity
                )

                if result.get("success"):

                    return {
                        "success": True,
                        "response": format_add_response(
                            product,
                            quantity
                        )
                    }

                return {
                    "success": False,
                    "response": result.get(
                        "message",
                        "Unable to add the product."
                    )
                }

            return {
                "success": False,
                "response": (
                    "I couldn't find that product "
                    "from your previous search."
                )
            }

    # --------------------------------------------------------
    # EXACT PRODUCT ADD
    # --------------------------------------------------------

    if is_add_intent(message):

        product = find_requested_product(
            message
        )

        if product:

            quantity = extract_quantity(
                message
            )

            result = add_to_cart(
                user_id,
                product.id,
                quantity
            )

            if result.get("success"):

                return {
                    "success": True,
                    "response": format_add_response(
                        product,
                        quantity
                    )
                }

            return {
                "success": False,
                "response": result.get(
                    "message",
                    "Unable to add the product."
                )
            }

    # --------------------------------------------------------
    # REMOVE FROM PREVIOUS SEARCH
    # --------------------------------------------------------

    if is_remove_intent(message):

        position = extract_product_position(
            message
        )

        if position is not None:

            product = get_last_search_product(
                position
            )

            if product:

                result = remove_from_cart(
                    user_id,
                    product.id
                )

                if result.get("success"):

                    return {
                        "success": True,
                        "response": format_remove_response(
                            product
                        )
                    }

                return {
                    "success": False,
                    "response": result.get(
                        "message",
                        "Unable to remove the product."
                    )
                }

            return {
                "success": False,
                "response": (
                    "I couldn't find that product "
                    "from your previous search."
                )
            }

        # ----------------------------------------------------
        # REMOVE EXACT PRODUCT BY NAME
        # ----------------------------------------------------

        product = find_requested_product(
            message
        )

        if product:

            result = remove_from_cart(
                user_id,
                product.id
            )

            if result.get("success"):

                return {
                    "success": True,
                    "response": format_remove_response(
                        product
                    )
                }

            return {
                "success": False,
                "response": result.get(
                    "message",
                    "Unable to remove the product."
                )
            }

    # --------------------------------------------------------
    # VIEW CART
    # --------------------------------------------------------

    if is_view_cart_intent(message):

        cart = view_cart(
            user_id
        )

        return {
            "success": True,
            "response": format_cart_response(
                cart
            )
        }

    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    if is_search_intent(message):

        max_price = extract_max_price(
            message
        )

        # ----------------------------------------------------
        # First use backend catalog search
        # ----------------------------------------------------

        try:

            search_result = search_catalog(
                keyword=message,
                max_price=max_price
            )

        except Exception as e:

            print(
                "Catalog search error:",
                str(e)
            )

            search_result = []

        # ----------------------------------------------------
        # If backend search returns nothing,
        # use local intelligent fallback.
        # ----------------------------------------------------

        if not search_result:

            fallback_products = search_products(
                message,
                max_price=max_price
            )

        else:

            fallback_products = [
                get_product_by_id(
                    item["id"]
                )
                for item in search_result
            ]

            fallback_products = [
                product
                for product in fallback_products
                if product is not None
            ]

        # ----------------------------------------------------
        # Remember results
        # ----------------------------------------------------

        if fallback_products:

            remember_search_results(
                fallback_products
            )

        # ----------------------------------------------------
        # Return deterministic search result
        # ----------------------------------------------------

        if fallback_products:

            response = format_search_response(
                fallback_products,
                max_price
            )

            # ------------------------------------------------
            # Optional cross-sell
            # ------------------------------------------------

            primary_product = fallback_products[0]

            try:

                recommendations = (
                    get_cross_sell_recommendations(
                        primary_product.id
                    )
                )

            except Exception as e:

                print(
                    "Cross-sell error:",
                    str(e)
                )

                recommendations = []

            if recommendations:

                recommendation = (
                    recommendations[0]
                )

                # Only recommend if it is not
                # already part of the search results.
                existing_ids = {
                    product.id
                    for product in fallback_products
                }

                if recommendation["id"] not in existing_ids:

                    response += (
                        f"\n\n💡 You might also like "
                        f"**{recommendation['name']}** "
                        f"for ₹{int(recommendation['price']):,}."
                    )

                    response += (
                        "\nWould you like me to add it "
                        "to your cart?"
                    )

                    session[
                        "pending_cross_sell"
                    ] = {
                        "product_id": recommendation["id"]
                    }

            return {
                "success": True,
                "response": response
            }

        # ----------------------------------------------------
        # No products
        # ----------------------------------------------------

        return {
            "success": True,
            "response": format_search_response(
                [],
                max_price
            )
        }

    # --------------------------------------------------------
    # PRODUCT DETAILS
    # --------------------------------------------------------

    product = find_requested_product(
        message
    )

    if product:

        details = get_product_details(
            product.id
        )

        if details:

            return {
                "success": True,
                "response": (
                    f"**{product.name}**\n\n"
                    f"Category: {product.category}\n"
                    f"Price: ₹{int(product.price):,}\n"
                    f"Stock available: {product.stock}\n\n"
                    f"{product.description}"
                )
            }

    # --------------------------------------------------------
    # OLLAMA FALLBACK
    # --------------------------------------------------------

    catalog = get_catalog_text()

    prompt = f"""
You are RevenuePilot, an AI shopping assistant.

You help customers shop from the following catalog.

CATALOG:
{catalog}

CUSTOMER MESSAGE:
{message}

RULES:

1. Only recommend products that exist in the catalog.
2. Never invent products.
3. Always use Indian Rupees (₹).
4. Never use $, USD, dollars, or other currencies.
5. Use the exact product name from the catalog.
6. Use the exact catalog price.
7. Be concise and helpful.
8. If the customer asks to add something to the cart,
   do not claim it was added unless the backend confirms it.
9. If the customer asks to remove something from the cart,
   do not claim it was removed unless the backend confirms it.
10. If the customer is asking for a product recommendation,
    recommend only relevant catalog products.
11. Do not invent stock quantities.
12. Do not invent discounts.
13. Do not claim payment has been completed.
"""

    response = ask_ollama(
        prompt
    )

    if not response:

        response = (
            "I can help you search products, "
            "add items to your cart, remove items, "
            "view your cart, and complete your purchase."
        )

    response = normalize_currency(
        response
    )

    return {
        "success": True,
        "response": response
    }