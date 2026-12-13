
import hashlib
from pathlib import Path

import mysql.connector
from fake_url import get_db_connection
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates


# ============================================================
# FASTAPI ROUTER
# ============================================================

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "Templates")
)


# ============================================================
# GET REQUEST - LOGIN PAGE
# ============================================================

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


# ============================================================
# POST REQUEST - LOGIN
# ============================================================

@router.post("/login")
def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):

    email = email.strip().lower()
    login_password = password

    print("----------------------------------------")
    print("LOGIN ATTEMPT")
    print("LOGIN EMAIL:", email)

    # ==========================================
    # EMPTY FIELD VALIDATION
    # ==========================================

    if not email or not login_password:

        return RedirectResponse(
            url="/login?error=invalid",
            status_code=303
        )

    # ==========================================
    # USER PASSWORD HASHING
    # ==========================================

    hashed_password = hashlib.sha256(
        login_password.encode("utf-8")
    ).hexdigest()

    connection = None
    cursor = None

    try:

        # ==========================================
        # DATABASE CONNECTION
        # ==========================================

        connection = get_db_connection()

        if connection is None:

            return RedirectResponse(
                url="/login?error=database",
                status_code=303
            )

        print("DATABASE CONNECTED:", connection.is_connected())

        cursor = connection.cursor()

        # ==========================================
        # FETCH USER DETAILS
        # ==========================================

        cursor.execute(
            """
            SELECT id, username, mobile, email, password, user_type
            FROM users
            WHERE LOWER(TRIM(email)) = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        print("FETCHED USER:", user)

        # ==========================================
        # EMAIL NOT FOUND
        # ==========================================

        if user is None:

            print("EMAIL NOT FOUND")

            return RedirectResponse(
                url="/login?error=email",
                status_code=303
            )

        db_id = user[0]
        db_username = user[1]
        db_password = str(user[4]).strip()
        db_user_type = str(user[5]).strip().lower()

        print("ID:", db_id)
        print("USERNAME:", db_username)
        print("USER TYPE:", db_user_type)

        # ==========================================
        # ADMIN LOGIN
        # ==========================================

        if db_user_type == "admin":

            print("LOGIN TYPE: ADMIN")

            # Admin password is plain text
            if db_password == login_password:

                print("ADMIN LOGIN SUCCESSFUL")

                request.session.clear()

                request.session["admin_logged_in"] = True
                request.session["admin_id"] = db_id
                request.session["admin_username"] = db_username

                return RedirectResponse(
                    url="/admin/dashboard",
                    status_code=303
                )

            # Wrong admin password
            return RedirectResponse(
                url="/login?error=password",
                status_code=303
            )

        # ==========================================
        # NORMAL USER LOGIN
        # ==========================================

        elif db_user_type == "user":

            print("LOGIN TYPE: USER")

            if db_password == hashed_password:

                print("USER LOGIN SUCCESSFUL")

                request.session.clear()

                request.session["user_id"] = db_id
                request.session["username"] = db_username

                return RedirectResponse(
                    url="/dashboard",
                    status_code=303
                )

            # Wrong user password
            return RedirectResponse(
                url="/login?error=password",
                status_code=303
            )

        # ==========================================
        # UNKNOWN USER TYPE
        # ==========================================

        else:

            print("UNKNOWN USER TYPE:", db_user_type)

            return RedirectResponse(
                url="/login?error=invalid",
                status_code=303
            )

    # ==========================================
    # DATABASE ERROR
    # ==========================================

    except mysql.connector.Error as error:

        print("DATABASE ERROR:", error)

        return RedirectResponse(
            url="/login?error=database",
            status_code=303
        )

    # ==========================================
    # SERVER ERROR
    # ==========================================

    except Exception as error:

        print("SERVER ERROR:", error)

        return RedirectResponse(
            url="/login?error=server",
            status_code=303
        )

    # ==========================================
    # CLOSE DATABASE CONNECTION
    # ==========================================

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
