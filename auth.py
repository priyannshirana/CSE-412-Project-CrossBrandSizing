import hashlib
import os

from database import db_cursor


def hash_password(password, salt_hex=None):
    if salt_hex is None:
        salt_hex = os.urandom(16).hex()
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 100000)
    return salt_hex + "$" + hashed.hex()


def user_from_row(row):
    address = row["user_address"]
    if address is None:
        address = ""
    user = {
        "user_key": row["user_key"],
        "name": row["user_name"],
        "email": row["email"],
        "address": address,
        "preferred_brands": [],
    }
    return user


def sign_up(name, email, password):
    name = str(name).strip()
    email = str(email).strip().lower()
    if name == "" or email == "" or password == "":
        return None, "Please fill in every field."
    if "@" not in email:
        return None, "Please enter a real email."
    if len(password) < 4:
        return None, "Password needs at least 4 characters."

    with db_cursor(commit=True) as cur:
        cur.execute("SELECT user_key FROM AppUser WHERE LOWER(email) = %s", (email,))
        existing = cur.fetchone()
        if existing is not None:
            return None, "An account with that email already exists."

        cur.execute(
            """
            INSERT INTO AppUser (user_key, user_name, user_address, email, password_hash)
            VALUES ((SELECT COALESCE(MAX(user_key), 0) + 1 FROM AppUser), %s, %s, %s, %s)
            RETURNING user_key, user_name, user_address, email
            """,
            (name, "", email, hash_password(password)),
        )
        new_row = cur.fetchone()

    return user_from_row(new_row), None


def log_in(email, password):
    email = str(email).strip().lower()
    if email == "" or password == "":
        return None, "Please enter your email and password."

    with db_cursor() as cur:
        cur.execute(
            """
            SELECT user_key, user_name, user_address, email, password_hash
            FROM AppUser
            WHERE LOWER(email) = %s
            """,
            (email,),
        )
        row = cur.fetchone()

    if row is None or row["password_hash"] is None:
        return None, "Wrong email or password."

    stored = row["password_hash"]
    salt_hex = stored.split("$")[0]
    if hash_password(password, salt_hex) != stored:
        return None, "Wrong email or password."

    return user_from_row(row), None


def update_profile(user_key, name, email, address):
    name = str(name).strip()
    email = str(email).strip().lower()
    address = str(address).strip()
    if name == "" or email == "":
        return None, "Name and email can't be empty."
    if "@" not in email:
        return None, "Please enter a real email."

    with db_cursor(commit=True) as cur:
        cur.execute(
            "SELECT user_key FROM AppUser WHERE LOWER(email) = %s AND user_key <> %s",
            (email, user_key),
        )
        existing = cur.fetchone()
        if existing is not None:
            return None, "Another account already uses that email."

        cur.execute(
            """
            UPDATE AppUser
            SET user_name = %s, email = %s, user_address = %s
            WHERE user_key = %s
            RETURNING user_key, user_name, user_address, email
            """,
            (name, email, address, user_key),
        )
        updated_row = cur.fetchone()

    if updated_row is None:
        return None, "Couldn't find your account."
    return user_from_row(updated_row), None
