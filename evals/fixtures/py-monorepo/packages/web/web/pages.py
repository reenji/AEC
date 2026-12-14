def discount_banner(pct):
    return f"<div class='banner'>{pct}% discount on everything!</div>"


def product_card(name, price):
    return f"<div class='card'><h2>{name}</h2><p>${price:.2f}</p></div>"
