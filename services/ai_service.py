import os
import re
import requests
from flask import session

from models.product import Product


OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:3b"
)


# Words that don't help us search the catalog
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
    "something",
    "to",
    "buy",
    "get",
    "please",
    "show",
    "me",
    "can",
    "you",
    "find",
    "under",
    "below",
    "less",
    "than",
    "within",
    "upto",
    "up",
    "rs",
    "rupees",
    "₹"
}


def extract_max_price(query):

    query = query.lower()

    patterns = [
        r"under\s*[₹rs.]*\s*(\d+(?:,\d+)*)",
        r"below\s*[₹rs.]*\s*(\d+(?:,\d+)*)",
        r"less\s+than\s*[₹rs.]*\s*(\d+(?:,\d+)*)",
        r"within\s*[₹rs.]*\s*(\d+(?:,\d+)*)",
        r"upto\s*[₹rs.]*\s*(\d+(?:,\d+)*)",
        r"up\s+to\s*[₹rs.]*\s*(\d+(?:,\d+)*)",
        r"[₹]\s*(\d+(?:,\d+)*)",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            query
        )

        if match:

            price = match.group(1)

            price = price.replace(",", "")

            return int(price)

    return None


def search_products(query):

    query = query.lower()

    max_price = extract_max_price(query)

    print("Maximum price:", max_price)

    words = re.findall(
        r"[a-zA-Z]+",
        query
    )

    keywords = [
        word
        for word in words
        if word not in STOP_WORDS
    ]

    keywords = [
        word
        for word in keywords
        if word not in {
            "budget",
            "price",
            "cost",
            "rupees"
        }
    ]

    print("Search keywords:", keywords)

    products = Product.query.all()

    matches = []

    for product in products:

        if product.stock <= 0:
            continue

        if (
            max_price is not None
            and product.price > max_price
        ):
            continue

        name = product.name.lower()
        category = product.category.lower()
        tags = (product.tags or "").lower()

        score = 0
        matched_keywords = []

        for keyword in keywords:

            if keyword in name:

                score += 3
                matched_keywords.append(keyword)

            elif keyword in tags:

                score += 2
                matched_keywords.append(keyword)

            elif keyword in category:

                score += 2
                matched_keywords.append(keyword)

        if len(set(matched_keywords)) >= 2:

            matches.append({
                "product": product,
                "score": score
            })

    matches.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return [
        item["product"]
        for item in matches
    ]


def get_catalog_text(products):

    if not products:

        return (
            "No matching products were found "
            "in the merchant catalog."
        )

    catalog = []

    for product in products:

        catalog.append(
            f"""
Product ID: {product.id}
Name: {product.name}
Description: {product.description}
Category: {product.category}
Price: ₹{product.price}
Stock: {product.stock}
Tags: {product.tags}
"""
        )

    return "\n".join(catalog)


def ask_ollama(user_message, catalog):

    prompt = f"""
You are RevenuePilot, an AI shopping assistant.

You help customers choose products from the
merchant's catalog.

IMPORTANT RULES:

1. ONLY recommend products present in the catalog.
2. NEVER invent a product.
3. NEVER invent a price.
4. NEVER invent specifications.
5. NEVER recommend an out-of-stock product.
6. Only recommend a product when it directly matches
   the customer's requested product type or need.
7. Do NOT stretch a weak keyword match into a recommendation.
8. If the customer asks for a type of product that is
   not available, clearly say that the catalog does not
   currently contain that type.
9. You may suggest an alternative ONLY when it is genuinely
   relevant and clearly label it as an alternative.
10. Always mention the actual product name and price.
11. Do not process payments.
12. Do not claim a purchase has been completed.

MERCHANT CATALOG:

{catalog}

CUSTOMER REQUEST:

{user_message}

Answer the customer naturally.
"""

    response = requests.post(

        f"{OLLAMA_URL}/api/generate",

        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        },

        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["response"]


def run_agent(user_message, user_id=1):

    import json

    # -------------------------------------------------
    # Import tools FIRST
    # -------------------------------------------------

    from services.tools import (
        search_catalog,
        get_product_details,
        add_to_cart,
        view_cart,
        remove_from_cart,
        get_cross_sell_recommendations
    )

    # -------------------------------------------------
    # RevenuePilot demo uses one fixed customer
    # -------------------------------------------------

    if not user_id:
        user_id = 1

    print("========================================")
    print("RevenuePilot Agent")
    print("User ID:", user_id)
    print("User message:", user_message)
    print("========================================")

    # -------------------------------------------------
    # Handle cross-sell confirmation
    # -------------------------------------------------

    confirmation_words = {
        "yes",
        "yeah",
        "yep",
        "sure",
        "okay",
        "ok",
        "add it",
        "add that",
        "do it",
        "please add it",
        "please add that",
        "add"
    }

    normalized_message = (
        user_message
        .strip()
        .lower()
    )

    pending_product_id = session.get(
        "pending_cross_sell_product_id"
    )

    print(
        "Pending cross-sell product:",
        pending_product_id
    )

    # -------------------------------------------------
    # CONFIRM CROSS-SELL
    # -------------------------------------------------

    if (
        pending_product_id is not None
        and normalized_message in confirmation_words
    ):

        try:

            pending_product_id = int(
                pending_product_id
            )

            print("----------------------------------------")
            print("Adding cross-sell product")
            print("User ID:", user_id)
            print(
                "Product ID:",
                pending_product_id
            )
            print("----------------------------------------")

            # Actually add the product
            add_result = add_to_cart(
                user_id=user_id,
                product_id=pending_product_id,
                quantity=1
            )

            print(
                "Add-to-cart result:",
                add_result
            )

            # -----------------------------------------
            # IMPORTANT:
            # Verify the cart after adding
            # -----------------------------------------

            cart_result = view_cart(
                user_id
            )

            print(
                "Cart after cross-sell:",
                cart_result
            )

            # -----------------------------------------
            # Only claim success if DB/cart confirms it
            # -----------------------------------------

            if (
                add_result.get("success")
                and cart_result.get("success")
            ):

                # Find the added product in cart
                added_product = None

                for item in cart_result.get(
                    "items",
                    []
                ):

                    if (
                        item.get("product_id")
                        == pending_product_id
                    ):

                        added_product = item
                        break

                if added_product:

                    # Clear pending recommendation
                    session.pop(
                        "pending_cross_sell_product_id",
                        None
                    )

                    session.modified = True

                    print(
                        "CROSS-SELL SUCCESS:"
                    )

                    print(
                        "Product:",
                        added_product.get("name")
                    )

                    print(
                        "Quantity:",
                        added_product.get("quantity")
                    )

                    print(
                        "Cart total:",
                        cart_result.get("total")
                    )

                    return {
                        "success": True,
                        "tool": "add_to_cart",
                        "results": {
                            "added": add_result,
                            "cart": cart_result
                        },
                        "response": (
                            f"{added_product['name']} "
                            f"has been added to your cart."
                        )
                    }

            # -----------------------------------------
            # If verification failed
            # -----------------------------------------

            print(
                "WARNING: Add-to-cart could not "
                "be verified."
            )

            return {
                "success": False,
                "tool": "add_to_cart",
                "results": {
                    "add_result": add_result,
                    "cart_result": cart_result
                },
                "response": (
                    "I couldn't verify that the "
                    "recommended product was added "
                    "to your cart."
                )
            }

        except Exception as e:

            print(
                "Cross-sell error:",
                str(e)
            )

            return {
                "success": False,
                "tool": "add_to_cart",
                "results": {},
                "response": (
                    "I couldn't add the recommended "
                    "product to your cart."
                )
            }

    # -------------------------------------------------
    # 1. Ask Ollama to select a tool
    # -------------------------------------------------

    router_prompt = f"""
You are the routing system for RevenuePilot.

Analyze the customer's request and select exactly ONE tool.

Available tools:

1. search_catalog
Use this when the customer wants to find products.

2. get_product_details
Use this when the customer asks about a specific product.

3. add_to_cart
Use this when the customer wants to add a product
to their shopping cart.

4. view_cart
Use this when the customer wants to see their cart,
cart items, quantities, or total.

5. remove_from_cart
Use this when the customer wants to remove a product
from their cart.

For add_to_cart return:

tool = add_to_cart
product_id = number
quantity = number

For view_cart return:

tool = view_cart

For remove_from_cart return:

tool = remove_from_cart
product_id = number

Examples:

Customer:
Add product 1 to my cart

Return:

tool = add_to_cart
product_id = 1
quantity = 1

Customer:
Add 2 of product 1 to my cart

Return:

tool = add_to_cart
product_id = 1
quantity = 2

Customer:
What's in my cart?

Return:

tool = view_cart

Customer:
Remove product 1 from my cart

Return:

tool = remove_from_cart
product_id = 1

IMPORTANT:

The keyword should describe the actual product
the customer wants.

For example:

Customer:
I need running shoes

keyword:
running shoes

Customer:
I need gym gloves

keyword:
gym gloves

Customer:
I need something for running

keyword:
running

Return ONLY valid JSON.

CUSTOMER REQUEST:

{user_message}
"""

    response = requests.post(

        f"{OLLAMA_URL}/api/generate",

        json={
            "model": OLLAMA_MODEL,
            "prompt": router_prompt,
            "stream": False,
            "format": "json"
        },

        timeout=120
    )

    response.raise_for_status()

    router_result = response.json()["response"]

    print(
        "Agent decision:",
        router_result
    )

    # -------------------------------------------------
    # 2. Parse JSON
    # -------------------------------------------------

    try:

        decision = json.loads(
            router_result
        )

    except json.JSONDecodeError:

        return {
            "success": False,
            "message": (
                "The AI returned an invalid "
                "tool decision."
            )
        }

    # -------------------------------------------------
    # Normalize null values
    # -------------------------------------------------

    if decision.get("category") == "null":
        decision["category"] = None

    if decision.get("keyword") == "null":
        decision["keyword"] = None

    if decision.get("max_price") == "null":
        decision["max_price"] = None

    # -------------------------------------------------
    # 3. Validate tool
    # -------------------------------------------------

    tool_name = decision.get(
        "tool"
    )

    allowed_tools = {
        "search_catalog",
        "get_product_details",
        "add_to_cart",
        "view_cart",
        "remove_from_cart"
    }

    if tool_name not in allowed_tools:

        return {
            "success": False,
            "message": (
                "The AI selected an invalid tool."
            )
        }

    # -------------------------------------------------
    # 4. Search catalog
    # -------------------------------------------------

    if tool_name == "search_catalog":

        keyword = decision.get(
            "keyword"
        )

        category = decision.get(
            "category"
        )

        max_price = decision.get(
            "max_price"
        )

        results = search_catalog(

            keyword=keyword,

            category=category,

            max_price=max_price
        )

        print(
            "Tool result:",
            results
        )

        # -------------------------------------------------
        # Cross-sell recommendation
        # -------------------------------------------------

        cross_sell = []

        if results:

            primary_product_id = (
                results[0]["id"]
            )

            cross_sell = (
                get_cross_sell_recommendations(
                    primary_product_id
                )
            )

        if cross_sell:

            recommendation = cross_sell[0]

            # Save recommended product
            # for the next "yes"
            session[
                "pending_cross_sell_product_id"
            ] = recommendation["id"]

            session.modified = True

            print(
                "Saved pending cross-sell:",
                recommendation["id"]
            )

            cross_sell_result = {
                "primary_products": results,
                "cross_sell": recommendation
            }

            final_response = (
                generate_final_response(
                    user_message,
                    cross_sell_result
                )
            )

            return {
                "success": True,
                "tool": "search_catalog",
                "results": cross_sell_result,
                "response": final_response
            }

        # -------------------------------------------------
        # No cross-sell available
        # -------------------------------------------------

        final_response = (
            generate_final_response(
                user_message,
                results
            )
        )

        return {
            "success": True,
            "tool": "search_catalog",
            "results": results,
            "response": final_response
        }

    # -------------------------------------------------
    # 5. Product details
    # -------------------------------------------------

    if tool_name == "get_product_details":

        product_id = decision.get(
            "product_id"
        )

        result = get_product_details(
            product_id
        )

        print(
            "Tool result:",
            result
        )

        final_response = (
            generate_final_response(
                user_message,
                result
            )
        )

        return {
            "success": True,
            "tool": "get_product_details",
            "results": result,
            "response": final_response
        }

    # -------------------------------------------------
    # 6. Add to cart
    # -------------------------------------------------

    if tool_name == "add_to_cart":

        product_id = decision.get(
            "product_id"
        )

        quantity = decision.get(
            "quantity",
            1
        )

        result = add_to_cart(

            user_id=user_id,

            product_id=product_id,

            quantity=quantity
        )

        print(
            "Tool result:",
            result
        )

        # Verify successful cart update
        cart_result = view_cart(
            user_id
        )

        print(
            "Cart after add:",
            cart_result
        )

        final_response = (
            generate_final_response(
                user_message,
                result
            )
        )

        return {
            "success": result.get(
                "success",
                False
            ),
            "tool": "add_to_cart",
            "results": {
                "add_result": result,
                "cart": cart_result
            },
            "response": final_response
        }

    # -------------------------------------------------
    # 7. View cart
    # -------------------------------------------------

    if tool_name == "view_cart":

        result = view_cart(
            user_id
        )

        print(
            "Tool result:",
            result
        )

        final_response = (
            generate_final_response(
                user_message,
                result
            )
        )

        return {
            "success": True,
            "tool": "view_cart",
            "results": result,
            "response": final_response
        }

    # -------------------------------------------------
    # 8. Remove from cart
    # -------------------------------------------------

    if tool_name == "remove_from_cart":

        product_id = decision.get(
            "product_id"
        )

        result = remove_from_cart(

            user_id=user_id,

            product_id=product_id
        )

        print(
            "Tool result:",
            result
        )

        final_response = (
            generate_final_response(
                user_message,
                result
            )
        )

        return {
            "success": True,
            "tool": "remove_from_cart",
            "results": result,
            "response": final_response
        }


def generate_final_response(
    user_message,
    tool_result
):

    prompt = f"""
You are RevenuePilot, an AI shopping assistant.

Answer the customer's request using ONLY the
information contained in the tool result.

STRICT RULES:

1. Never invent products.
2. Never invent prices.
3. Never invent stock.
4. Never invent specifications.
5. If no products were found, say so clearly.
6. Keep the response concise and natural.
7. If products were found, mention their names and prices.
8. Respect the customer's budget.
9. Do not claim that an order was placed.
10. Do not claim that payment was completed.
11. If the tool result contains "cross_sell", recommend
    that product as an optional complementary product.
12. Clearly distinguish the customer's requested product
    from the optional cross-sell recommendation.
13. Ask whether the customer wants the recommended
    complementary product added to their cart.
14. Never claim that the cross-sell product was added
    unless the tool result confirms it.
15. If the tool result confirms that a product was added,
    clearly tell the customer that it was added.

CUSTOMER REQUEST:

{user_message}

TOOL RESULT:

{tool_result}

Give the customer a helpful final response.
"""

    response = requests.post(

        f"{OLLAMA_URL}/api/generate",

        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        },

        timeout=120
    )

    response.raise_for_status()

    return response.json()["response"]