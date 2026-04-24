import hashlib
from db import connect_db


def login(username, password):
    conn = connect_db()
    cursor = conn.cursor()
    hash_pass = hashlib.sha256(password.encode()).hexdigest()
    query = "SELECT * FROM users WHERE username=%s AND password=%s"
    cursor.execute(query, (username, hash_pass))
    user = cursor.fetchone()
    conn.close()
    return user


print(hashlib.sha256("admin123".encode()).hexdigest())
