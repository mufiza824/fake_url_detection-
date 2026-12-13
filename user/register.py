
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from mysql.connector import Error
import hashlib
import random
import string
import re

from fake_url import get_db_connection
from admin.admin_settings import create_admin_notification


# ==================================================
# ROUTER
# ==================================================

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "Templates")
)


# ==================================================
# CAPTCHA GENERATOR
# ==================================================

def generate_captcha():
    return ''.join(
        random.choices(
            string.ascii_uppercase + string.digits,
            k=5
        )
    )


# ==================================================
# GET REQUEST - REGISTRATION PAGE
# ==================================================

@router.get("/register")
def register_page(request: Request):

    captcha = generate_captcha()

    return templates.TemplateResponse(
        request=request,
        name="registration.html",
        context={"captcha": captcha}
    )


# ==================================================
# REFRESH CAPTCHA
# ==================================================

@router.get("/refresh-captcha")
def refresh_captcha(request: Request):

    captcha = generate_captcha()

    return templates.TemplateResponse(
        request=request,
        name="registration.html",
        context={"captcha": captcha}
    )


# ==================================================
# POST REQUEST - REGISTER USER
# ==================================================

@router.post("/register")
def register_user(
    username: str = Form(...),
    mobile: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    captcha: str = Form(...),
    captcha_answer: str = Form(...)
):

    username = username.strip()
    mobile = mobile.strip()
    email = email.strip().lower()

    # USERNAME VALIDATION

    if not re.fullmatch(r"[A-Za-z ]+", username):
        return RedirectResponse(
            url="/register?error=username",
            status_code=303
        )

    # MOBILE VALIDATION

    if not re.fullmatch(r"[0-9]{10}", mobile):
        return RedirectResponse(
            url="/register?error=mobile",
            status_code=303
        )

    # EMAIL VALIDATION

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        return RedirectResponse(
            url="/register?error=email",
            status_code=303
        )

    # PASSWORD VALIDATION

    password_pattern = (
        r"^(?=.*[a-zA-Z])"
        r"(?=.*\d)"
        r"(?=.*[^a-zA-Z\d\s])"
        r".{8,}$"
    )

    if not re.fullmatch(password_pattern, password):
        return RedirectResponse(
            url="/register?error=password",
            status_code=303
        )

    # CONFIRM PASSWORD

    if password != confirm_password:
        return RedirectResponse(
            url="/register?error=confirm",
            status_code=303
        )

    # CAPTCHA VALIDATION

    if captcha.strip().upper() != captcha_answer.strip().upper():
        return RedirectResponse(
            url="/register?error=captcha",
            status_code=303
        )

    connection = None
    cursor = None

    try:

        # DATABASE CONNECTION

        connection = get_db_connection()

        if connection is None:
            return RedirectResponse(
                url="/register?error=database",
                status_code=303
            )

        cursor = connection.cursor()

        # CHECK EXISTING EMAIL

        cursor.execute(
            "SELECT id FROM users WHERE LOWER(TRIM(email)) = %s",
            (email,)
        )

        if cursor.fetchone():
            return RedirectResponse(
                url="/register?error=email_exists",
                status_code=303
            )

        # CHECK EXISTING MOBILE

        cursor.execute(
            "SELECT id FROM users WHERE mobile = %s",
            (mobile,)
        )

        if cursor.fetchone():
            return RedirectResponse(
                url="/register?error=mobile_exists",
                status_code=303
            )

        # PASSWORD HASHING

        hashed_password = hashlib.sha256(
            password.encode("utf-8")
        ).hexdigest()

        # INSERT USER

        cursor.execute(
            """
            INSERT INTO users
                (username, mobile, email, password, user_type)
            VALUES
                (%s, %s, %s, %s, %s)
            """,
            (
                username,
                mobile,
                email,
                hashed_password,
                "user"
            )
        )

        # SAVE NEW USER ID

        new_user_id = cursor.lastrowid

        # COMMIT DATABASE

        connection.commit()

        # CREATE ADMIN NOTIFICATION

        create_admin_notification(
            "new_user",
            "New User Registered",
            f"{username} has registered a new account.",
            new_user_id
        )

        # REGISTRATION SUCCESS

        return RedirectResponse(
            url="/register?success=registered",
            status_code=303
        )

    except Error:

        if connection is not None and connection.is_connected():
            connection.rollback()

        return RedirectResponse(
            url="/register?error=database",
            status_code=303
        )

    except Exception:

        if connection is not None and connection.is_connected():
            connection.rollback()

        return RedirectResponse(
            url="/register?error=server",
            status_code=303
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
