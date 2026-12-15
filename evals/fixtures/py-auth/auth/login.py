from auth.passwords import verify_password


def login(db, email, password):
    row = db.execute("SELECT password_hash FROM users WHERE email = ?", (email,)).fetchone()
    return row is not None and verify_password(password, row[0])
