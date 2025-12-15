import pymysql
import bcrypt

db = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="cybertestsystem"
)

cursor = db.cursor()
cursor.execute("SELECT user_id, password FROM users")
users = cursor.fetchall()

for user_id, plain_pw in users:
    # Skip already hashed passwords
    if plain_pw.startswith("$2b$"):
        continue

    hashed = bcrypt.hashpw(plain_pw.encode(), bcrypt.gensalt())
    cursor.execute(
        "UPDATE users SET password=%s WHERE user_id=%s",
        (hashed.decode(), user_id)
    )

db.commit()
db.close()

print("Passwords successfully hashed.")
