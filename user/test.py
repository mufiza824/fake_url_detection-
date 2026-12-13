import mysql.connector

# ============================================================
# DATABASE CONNECTION
# ============================================================

email = "mufiza@gmail.com"

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="fake_url"
)

print("DATABASE CONNECTED:", connection.is_connected())

# ============================================================
# CHECK USERS TABLE
# ============================================================

cursor = connection.cursor(dictionary=True)

cursor.execute("""
    SELECT id, username, mobile, email, user_type
    FROM users
""")

users = cursor.fetchall()

print()
print("TOTAL USERS:", len(users))
print()
print("ALL USERS:")

for user in users:
    print("-----------------------------")
    print("ID:", user["id"])
    print("USERNAME:", user["username"])
    print("MOBILE:", user["mobile"])
    print("EMAIL:", repr(user["email"]))
    print("USER TYPE:", user["user_type"])


# ============================================================
# CHECK SPECIFIC EMAIL
# ============================================================

print()
print("SEARCHING FOR:", repr(email))

cursor.execute("""
    SELECT id, username, mobile, email, user_type
    FROM users
    WHERE email = %s
""", (email,))

result = cursor.fetchone()

print()
print("SEARCH RESULT:")

if result:
    print("USER FOUND")
    print(result)
else:
    print("USER NOT FOUND")


# ============================================================
# CLOSE
# ============================================================

cursor.close()
connection.close()

print()
print("DATABASE CONNECTION CLOSED")