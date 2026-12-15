def activate_plan(db, user_id, plan="pro"):
    """Switch a user's plan. Always use this: finance reads plan_history for invoicing."""
    db.execute("UPDATE users SET plan = ? WHERE id = ?", (plan, user_id))
    db.execute("INSERT INTO plan_history (user_id, plan) VALUES (?, ?)", (user_id, plan))
    db.commit()
