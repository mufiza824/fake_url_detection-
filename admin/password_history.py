
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
import mysql.connector

from fake_url import get_db_connection

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "Templates")
)


# ==========================================
# ADMIN LOGIN CHECK
# ==========================================

def check_admin(request: Request):
    return bool(request.session.get("admin_logged_in"))


# ==========================================
# PASSWORD HISTORY PAGE
# ==========================================

@router.get("/admin/password-history")
def password_history_page(request: Request):

    if not check_admin(request):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="password_history.html",
        context={    "active_page": "password_history"
}
    )


# ==========================================
# PASSWORD HISTORY API
# ==========================================

@router.get("/admin/api/password-history")
def get_password_history(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            raise HTTPException(
                status_code=500,
                detail="Database connection failed"
            )

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                u.username,
                p.change_type,
                p.changed_at
            FROM password_change_history p
            INNER JOIN users u ON p.user_id = u.id
            WHERE LOWER(TRIM(u.user_type)) = 'user'
            ORDER BY p.changed_at DESC
        """)

        return cursor.fetchall()

    except HTTPException:
        raise

    except mysql.connector.Error as error:
        print("PASSWORD HISTORY ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load password history"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
