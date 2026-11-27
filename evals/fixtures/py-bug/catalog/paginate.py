def paginate(items, page, per_page):
    """Return the items of a 1-based page."""
    start = page * per_page
    return items[start:start + per_page]
