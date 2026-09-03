from extensions import db

from models.product import Product
from models.cart import CartItem
from models.order import Order, OrderItem


# ============================================================
# SEARCH CATALOG
# ============================================================

def search_catalog(
    keyword=None,
    category=None,
    max_price=None
):
    """
    Search products in the merchant catalog.

    Supports:
    - Product keywords
    - Natural-language queries
    - Price limits
    - Category filters
    - Stock filtering
    """

    query = Product.query

    # --------------------------------------------------------
    # PRICE FILTER
    # --------------------------------------------------------

    if max_price is not None:

        try:
            max_price = float(max_price)

            query = query.filter(
                Product.price <= max_price
            )

        except (
            TypeError,
            ValueError
        ):
            pass

    # --------------------------------------------------------
    # STOCK FILTER
    # --------------------------------------------------------

    query = query.filter(
        Product.stock > 0
    )

    products = query.all()

    # --------------------------------------------------------
    # KEYWORD MATCHING
    # --------------------------------------------------------

    if keyword:

        keyword = keyword.lower().strip()

        # Words that do not represent products
        ignored_words = {
            "under",
            "below",
            "less",
            "than",
            "upto",
            "up",
            "to",
            "within",
            "price",
            "cost",
            "rs",
            "inr",
            "rupees",
            "₹",
            "for",
            "me",
            "find",
            "show",
            "give",
            "get",
            "looking",
            "need",
            "want",
            "some",
            "a",
            "an",
            "the",
            "product",
            "products",
            "item",
            "items"
        }

        # ----------------------------------------------------
        # Clean search words
        # ----------------------------------------------------

        keyword_words = []

        for word in keyword.split():

            clean_word = (
                word
                .replace("₹", "")
                .replace(",", "")
                .replace(".", "")
                .strip()
            )

            if clean_word.isdigit():
                continue

            if clean_word in ignored_words:
                continue

            if clean_word:
                keyword_words.append(
                    clean_word
                )

        # ----------------------------------------------------
        # Product-type rules
        #
        # These prevent:
        #
        # "running shoes"
        #
        # from returning:
        #
        # "running socks"
        # ----------------------------------------------------

        required_terms = []

        if (
            "running shoes" in keyword
            or (
                "running" in keyword
                and "shoe" in keyword
            )
        ):

            required_terms = [
                [
                    "shoe",
                    "shoes",
                    "footwear",
                    "sneaker",
                    "sneakers"
                ],
                [
                    "running",
                    "run",
                    "jogging",
                    "jog"
                ]
            ]

        elif (
            "gym gloves" in keyword
            or (
                "gym" in keyword
                and "glove" in keyword
            )
        ):

            required_terms = [
                [
                    "glove",
                    "gloves"
                ]
            ]

        elif (
            "running socks" in keyword
            or (
                "running" in keyword
                and "sock" in keyword
            )
        ):

            required_terms = [
                [
                    "sock",
                    "socks"
                ]
            ]

        elif (
            "sports bottle" in keyword
            or "water bottle" in keyword
            or "bottle" in keyword
        ):

            required_terms = [
                [
                    "bottle",
                    "water",
                    "hydration"
                ]
            ]

        elif (
            "smart watch" in keyword
            or "smartwatch" in keyword
            or "watch" in keyword
        ):

            required_terms = [
                [
                    "watch",
                    "smartwatch"
                ]
            ]

        elif (
            "running t-shirt" in keyword
            or "running tshirt" in keyword
            or "t-shirt" in keyword
            or "tshirt" in keyword
        ):

            required_terms = [
                [
                    "shirt",
                    "t-shirt",
                    "tshirt",
                    "tee"
                ]
            ]

        # ----------------------------------------------------
        # Synonyms
        # ----------------------------------------------------

        synonyms = {
            "shoe": [
                "shoe",
                "shoes",
                "footwear",
                "sneaker",
                "sneakers"
            ],

            "shoes": [
                "shoe",
                "shoes",
                "footwear",
                "sneaker",
                "sneakers"
            ],

            "running": [
                "running",
                "run",
                "jogging",
                "jog"
            ],

            "sock": [
                "sock",
                "socks"
            ],

            "socks": [
                "sock",
                "socks"
            ],

            "glove": [
                "glove",
                "gloves"
            ],

            "gloves": [
                "glove",
                "gloves"
            ],

            "bottle": [
                "bottle",
                "water",
                "hydration"
            ],

            "water": [
                "bottle",
                "water",
                "hydration"
            ],

            "watch": [
                "watch",
                "smartwatch"
            ],

            "smartwatch": [
                "watch",
                "smartwatch"
            ],

            "shirt": [
                "shirt",
                "t-shirt",
                "tshirt",
                "tee"
            ],

            "tshirt": [
                "shirt",
                "t-shirt",
                "tshirt",
                "tee"
            ],

            "gym": [
                "gym",
                "fitness",
                "workout",
                "training"
            ],

            "fitness": [
                "gym",
                "fitness",
                "workout",
                "training"
            ]
        }

        filtered_products = []

        for product in products:

            name = (
                product.name or ""
            ).lower()

            description = (
                product.description or ""
            ).lower()

            tags = (
                product.tags or ""
            ).lower()

            product_category = (
                product.category or ""
            ).lower()

            product_text = " ".join([
                name,
                description,
                tags,
                product_category
            ])

            # ------------------------------------------------
            # REQUIRED PRODUCT TYPE CHECK
            # ------------------------------------------------

            if required_terms:

                requirements_satisfied = True

                for term_group in required_terms:

                    group_found = any(
                        term in product_text
                        for term in term_group
                    )

                    if not group_found:

                        requirements_satisfied = False

                        break

                if not requirements_satisfied:
                    continue

            # ------------------------------------------------
            # Score matching
            # ------------------------------------------------

            score = 0

            matched_words = 0

            for word in keyword_words:

                word_matched = False

                # Exact name match = strongest
                if word in name:

                    score += 6
                    word_matched = True

                # Tags
                elif word in tags:

                    score += 5
                    word_matched = True

                # Category
                elif word in product_category:

                    score += 4
                    word_matched = True

                # Description
                elif word in description:

                    score += 2
                    word_matched = True

                # Synonyms
                else:

                    for synonym in synonyms.get(
                        word,
                        []
                    ):

                        if synonym in product_text:

                            score += 3
                            word_matched = True

                            break

                if word_matched:

                    matched_words += 1

            # ------------------------------------------------
            # If no words matched, reject
            # ------------------------------------------------

            if (
                keyword_words
                and matched_words == 0
            ):
                continue

            # ------------------------------------------------
            # For normal searches require meaningful match
            # ------------------------------------------------

            if (
                len(keyword_words) >= 2
                and matched_words < 1
            ):
                continue

            # Bonus when multiple terms match
            if matched_words >= 2:

                score += 4

            filtered_products.append({
                "product": product,
                "score": score
            })

        # Sort best matches first
        filtered_products.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        products = [
            item["product"]
            for item in filtered_products
        ]

    # --------------------------------------------------------
    # CATEGORY FILTER
    # --------------------------------------------------------

    if category:

        category_lower = (
            category.lower().strip()
        )

        category_matches = [

            product

            for product in products

            if category_lower in (
                product.category or ""
            ).lower()
        ]

        if category_matches:

            products = category_matches

    # --------------------------------------------------------
    # RETURN CLEAN DATA
    # --------------------------------------------------------

    return [

        {
            "id": product.id,

            "name": product.name,

            "description": product.description,

            "category": product.category,

            "price": product.price,

            "stock": product.stock,

            "tags": product.tags
        }

        for product in products
    ]


# ============================================================
# GET PRODUCT DETAILS
# ============================================================

def get_product_details(product_id):

    product = Product.query.get(
        product_id
    )

    if not product:

        return {
            "success": False,
            "message": "Product not found."
        }

    return {

        "success": True,

        "product": {

            "id": product.id,

            "name": product.name,

            "description": product.description,

            "category": product.category,

            "price": product.price,

            "stock": product.stock,

            "tags": product.tags
        }
    }


# ============================================================
# ADD TO CART
# ============================================================

def add_to_cart(
    user_id,
    product_id,
    quantity
):

    product = Product.query.get(
        product_id
    )

    if not product:

        return {
            "success": False,
            "message": "Product not found."
        }

    if product.stock <= 0:

        return {
            "success": False,
            "message": "This product is out of stock."
        }

    if quantity <= 0:

        return {
            "success": False,
            "message": "Quantity must be at least 1."
        }

    cart_item = CartItem.query.filter_by(

        user_id=user_id,

        product_id=product_id

    ).first()

    if cart_item:

        new_quantity = (
            cart_item.quantity
            + quantity
        )

        if new_quantity > product.stock:

            return {

                "success": False,

                "message": (
                    f"Only {product.stock} "
                    f"units are available."
                )
            }

        cart_item.quantity = new_quantity

    else:

        if quantity > product.stock:

            return {

                "success": False,

                "message": (
                    f"Only {product.stock} "
                    f"units are available."
                )
            }

        cart_item = CartItem(

            user_id=user_id,

            product_id=product_id,

            quantity=quantity
        )

        db.session.add(
            cart_item
        )

    db.session.commit()

    return {

        "success": True,

        "message": (
            f"{product.name} "
            f"added to your cart."
        ),

        "product": {

            "id": product.id,

            "name": product.name,

            "price": product.price,

            "quantity": cart_item.quantity
        }
    }


# ============================================================
# VIEW CART
# ============================================================

def view_cart(user_id):

    items = CartItem.query.filter_by(
        user_id=user_id
    ).all()

    cart = []

    total = 0

    cart_count = 0

    for item in items:

        subtotal = (
            item.product.price
            * item.quantity
        )

        total += subtotal

        cart_count += item.quantity

        cart.append({

            "product_id": item.product.id,

            "name": item.product.name,

            "price": item.product.price,

            "quantity": item.quantity,

            "subtotal": subtotal
        })

    return {

        "success": True,

        "items": cart,

        "total": total,

        "cart_count": cart_count
    }


# ============================================================
# REMOVE FROM CART
# ============================================================

def remove_from_cart(
    user_id,
    product_id
):

    item = CartItem.query.filter_by(

        user_id=user_id,

        product_id=product_id

    ).first()

    if not item:

        return {

            "success": False,

            "message": (
                "Product is not in your cart."
            )
        }

    product_name = item.product.name

    db.session.delete(
        item
    )

    db.session.commit()

    return {

        "success": True,

        "message": (
            f"{product_name} "
            "removed from your cart."
        )
    }


# ============================================================
# UPDATE CART QUANTITY
# ============================================================

def update_cart_quantity(
    user_id,
    product_id,
    quantity
):

    item = CartItem.query.filter_by(

        user_id=user_id,

        product_id=product_id

    ).first()

    if not item:

        return {

            "success": False,

            "message": (
                "Product is not in your cart."
            )
        }

    product = Product.query.get(
        product_id
    )

    if not product:

        return {

            "success": False,

            "message": "Product not found."
        }

    if quantity <= 0:

        db.session.delete(
            item
        )

        db.session.commit()

        return {

            "success": True,

            "message": (
                "Product removed "
                "from your cart."
            )
        }

    if quantity > product.stock:

        return {

            "success": False,

            "message": (
                f"Only {product.stock} "
                "units are available."
            )
        }

    item.quantity = quantity

    db.session.commit()

    return {

        "success": True,

        "message": "Cart updated.",

        "quantity": item.quantity,

        "subtotal": (
            product.price
            * item.quantity
        )
    }


# ============================================================
# CREATE ORDER
# ============================================================

def create_order(
    user_id,
    payment_id=None
):

    items = CartItem.query.filter_by(
        user_id=user_id
    ).all()

    if not items:

        return {

            "success": False,

            "message": (
                "Your cart is empty."
            )
        }

    # --------------------------------------------------------
    # Validate stock
    # --------------------------------------------------------

    for item in items:

        product = Product.query.get(
            item.product_id
        )

        if not product:

            return {

                "success": False,

                "message": (
                    f"Product ID "
                    f"{item.product_id} "
                    "is no longer available."
                )
            }

        if item.quantity > product.stock:

            return {

                "success": False,

                "message": (
                    f"Only {product.stock} "
                    f"units of {product.name} "
                    "are available."
                )
            }

    # --------------------------------------------------------
    # Calculate total
    # --------------------------------------------------------

    total = 0

    for item in items:

        total += (
            item.product.price
            * item.quantity
        )

    # --------------------------------------------------------
    # Create order
    # --------------------------------------------------------

    order = Order(

        user_id=user_id,

        total_amount=total,

        status="placed",

        payment_id=payment_id
    )

    db.session.add(
        order
    )

    db.session.flush()

    # --------------------------------------------------------
    # Create order items
    # --------------------------------------------------------

    for item in items:

        product = Product.query.get(
            item.product_id
        )

        subtotal = (
            product.price
            * item.quantity
        )

        order_item = OrderItem(

            order_id=order.id,

            product_id=product.id,

            product_name=product.name,

            price=product.price,

            quantity=item.quantity,

            subtotal=subtotal
        )

        db.session.add(
            order_item
        )

        # Reduce inventory
        product.stock -= item.quantity

    # --------------------------------------------------------
    # Clear cart
    # --------------------------------------------------------

    for item in items:

        db.session.delete(
            item
        )

    db.session.commit()

    return {

        "success": True,

        "message": (
            f"Order #{order.id} "
            "placed successfully."
        ),

        "order_id": order.id,

        "total": total,

        "status": order.status
    }


# ============================================================
# CROSS-SELL RECOMMENDATIONS
# ============================================================

def get_cross_sell_recommendations(
    product_id
):
    """
    Return relevant complementary products.

    The recommendation is intentionally product-specific
    so unrelated products are not suggested.
    """

    product = Product.query.get(
        product_id
    )

    if not product:
        return []

    # --------------------------------------------------------
    # Product-specific complementary products
    #
    # Product IDs based on your current catalog:
    #
    # 1 = Stride X1 Running Shoes
    # 2 = Performance Running Socks
    # 3 = AeroFit Running T-Shirt
    # 4 = FitTrack Smart Watch
    # 5 = HydroMax Sports Bottle
    # 6 = PowerGrip Gym Gloves
    # --------------------------------------------------------

    cross_sell_map = {

        # Running shoes → running socks
        1: [2],

        # Running socks → running shoes
        2: [1],

        # Running T-Shirt → running shoes
        3: [1],

        # Sports bottle → running shoes
        5: [1]
    }

    recommended_ids = (
        cross_sell_map.get(
            product_id,
            []
        )
    )

    if not recommended_ids:
        return []

    products = Product.query.filter(

        Product.id.in_(
            recommended_ids
        ),

        Product.stock > 0

    ).all()

    return [

        {

            "id": product.id,

            "name": product.name,

            "description": product.description,

            "category": product.category,

            "price": product.price,

            "stock": product.stock,

            "tags": product.tags

        }

        for product in products
    ]