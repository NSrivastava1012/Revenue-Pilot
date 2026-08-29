from models.product import Product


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