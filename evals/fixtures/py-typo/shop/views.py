from shop.labels import CHECKOUT_BUTTON, CART_TITLE


def render_cart(items):
    lines = [CART_TITLE] + [f"- {i}" for i in items]
    return "\n".join(lines + [f"[{CHECKOUT_BUTTON}]"])
