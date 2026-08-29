from extensions import db

from models.product import Product
from models.cart import CartItem
from models.order import Order, OrderItem


def search_catalog(
    keyword=None,
    category=None,
    max_price=None
):
    """
    Search products in the merchant catalog.
    """

    query = Product.query

    # -----------------------------
    # Price filter
    # -----------------------------

    if max_price is not None:

        query = query.filter(
            Product.price <= max_price
        )

    # -----------------------------
    # Stock filter
    # -----------------------------

    query = query.filter(
        Product.stock > 0
    )

    products = query.all()

    # -----------------------------
    # Keyword matching
    # -----------------------------

    if keyword:

        keyword_words = [
            word.lower()
            for word in keyword.split()
        ]

        filtered_products = []

        for product in products:

            name = product.name.lower()
            description = product.description.lower()
            tags = (
                product.tags or ""
            ).lower()

            # Product name gets the strongest priority
            name_matches = sum(
                word in name
                for word in keyword_words
            )

            # Tags are useful but weaker
            tag_matches = sum(
                word in tags
                for word in keyword_words
            )

            # A product is considered a strong match
            # when the important words occur in its name
            # or multiple relevant tags match.

            if name_matches >= len(keyword_words):

                filtered_products.append(product)

            elif tag_matches >= len(keyword_words):

                filtered_products.append(product)

        products = filtered_products

    # -----------------------------
    # Category filter
    # -----------------------------

    if category:

        category_lower = category.lower()

        category_matches = [
            product
            for product in products
            if category_lower in product.category.lower()
        ]

        # Don't eliminate valid keyword matches if
        # Ollama guessed a category that isn't used
        # in our database.
        if category_matches:

            products = category_matches

    # -----------------------------
    # Return clean data
    # -----------------------------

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

def add_to_cart(
    user_id,
    product_id,
    quantity=1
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
            cart_item.quantity + quantity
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

def view_cart(user_id):

    items = CartItem.query.filter_by(
        user_id=user_id
    ).all()

    cart = []

    total = 0

    for item in items:

        subtotal = (
            item.product.price *
            item.quantity
        )

        total += subtotal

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
        "total": total
    }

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
            "message": "Product is not in your cart."
        }

    product_name = item.product.name

    db.session.delete(item)

    db.session.commit()

    return {
        "success": True,
        "message": (
            f"{product_name} "
            f"removed from your cart."
        )
    }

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
            "message": "Product is not in your cart."
        }

    product = Product.query.get(product_id)

    if not product:
        return {
            "success": False,
            "message": "Product not found."
        }

    if quantity <= 0:

        db.session.delete(item)

        db.session.commit()

        return {
            "success": True,
            "message": "Product removed from your cart."
        }

    if quantity > product.stock:

        return {
            "success": False,
            "message": f"Only {product.stock} units are available."
        }

    item.quantity = quantity

    db.session.commit()

    return {
        "success": True,
        "message": "Cart updated.",
        "quantity": item.quantity,
        "subtotal": product.price * item.quantity
    }

def create_order(user_id):

    items = CartItem.query.filter_by(
        user_id=user_id
    ).all()

    if not items:

        return {
            "success": False,
            "message": "Your cart is empty."
        }

    # -----------------------------
    # Validate stock
    # -----------------------------

    for item in items:

        product = Product.query.get(
            item.product_id
        )

        if not product:

            return {
                "success": False,
                "message": (
                    f"Product ID {item.product_id} "
                    "is no longer available."
                )
            }

        if item.quantity > product.stock:

            return {
                "success": False,
                "message": (
                    f"Only {product.stock} units of "
                    f"{product.name} are available."
                )
            }

    # -----------------------------
    # Calculate total
    # -----------------------------

    total = 0

    for item in items:

        total += (
            item.product.price *
            item.quantity
        )

    # -----------------------------
    # Create order
    # -----------------------------

    order = Order(

        user_id=user_id,

        total_amount=total,

        status="placed"
    )

    db.session.add(order)

    db.session.flush()

    # -----------------------------
    # Create order items
    # -----------------------------

    for item in items:

        product = Product.query.get(
            item.product_id
        )

        subtotal = (
            product.price *
            item.quantity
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

    # -----------------------------
    # Clear cart
    # -----------------------------

    for item in items:

        db.session.delete(item)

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

def get_cross_sell_recommendations(product_id):
    """
    Find relevant complementary products for a purchased/viewed product.
    """

    product = Product.query.get(product_id)

    if not product:
        return []

    # Complementary product relationships
    complementary_tags = {
        "running": ["socks", "bottle", "hydration"],
        "shoes": ["socks", "bottle", "hydration"],
        "gym": ["gloves", "bottle", "workout"],
        "gloves": ["shoes", "bottle", "workout"],
        "fitness": ["bottle", "gloves", "workout"],
    }

    product_text = (
        f"{product.name} "
        f"{product.category} "
        f"{product.tags or ''}"
    ).lower()

    desired_tags = set()

    for key, tags in complementary_tags.items():
        if key in product_text:
            desired_tags.update(tags)

    if not desired_tags:
        return []

    candidates = Product.query.filter(
        Product.id != product.id,
        Product.stock > 0
    ).all()

    recommendations = []

    for candidate in candidates:

        candidate_text = (
            f"{candidate.name} "
            f"{candidate.category} "
            f"{candidate.tags or ''}"
        ).lower()

        score = 0

        for tag in desired_tags:
            if tag in candidate_text:
                score += 1

        if score > 0:
            recommendations.append({
                "product": candidate,
                "score": score
            })

    recommendations.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return [
        {
            "id": item["product"].id,
            "name": item["product"].name,
            "description": item["product"].description,
            "category": item["product"].category,
            "price": item["product"].price,
            "stock": item["product"].stock,
            "tags": item["product"].tags
        }
        for item in recommendations[:2]
    ]

def get_cross_sell_recommendations(product_id):
    """
    Return relevant complementary products
    for a primary product.
    """

    product = Product.query.get(product_id)

    if not product:
        return []

    # Product-specific cross-sell rules
    cross_sell_map = {
        1: [2],  # Running shoes -> Running socks
        2: [1],  # Running socks -> Running shoes
        3: [1],  # Running T-shirt -> Running shoes
        5: [1],  # Sports bottle -> Running shoes
        6: [1],  # Gym gloves -> Running shoes
    }

    recommended_ids = cross_sell_map.get(
        product_id,
        []
    )

    if not recommended_ids:
        return []

    products = Product.query.filter(
        Product.id.in_(recommended_ids),
        Product.stock > 0
    ).all()

    return [
        {
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "category": item.category,
            "price": item.price,
            "stock": item.stock,
            "tags": item.tags
        }
        for item in products
    ]