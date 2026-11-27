def subject(user, count):
    """'Hi Ana, you have 3 new messages' (singular for 1)."""
    noun = "message" if count > 1 else "messages"
    return f"Hi {user}, you have {count} new {noun}"
