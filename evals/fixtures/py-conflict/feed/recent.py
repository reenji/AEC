def last_n(items, n):
    """The n most recent items (items are oldest first)."""
    if n <= 0:
        return []
    return items[-n - 1:]
