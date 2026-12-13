
from pathlib import Path

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from fake_url import get_db_connection


# ============================================================
# ROUTER AND TEMPLATE SETTINGS
# ============================================================

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "Templates")
)


# ============================================================
# MANAGE USERS PAGE
# ============================================================

@router.get("/admin/manage-users")
def manage_users_page(request: Request):

    if not request.session.get("admin_logged_in"):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="manage_users.html",
        context={    "active_page": "manage_users"
}
    )


# ============================================================
# FETCH USERS API
# ============================================================

@router.get("/admin/api/manage-users")
def get_manage_users(
    request: Request,
    search: str = ""
):

    if not request.session.get("admin_logged_in"):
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

        search_value = f"%{search.strip()}%"

        cursor.execute(
            """
            SELECT id, username, mobile, email, user_type
            FROM users
            WHERE LOWER(TRIM(user_type)) = 'user'
            AND (
                username LIKE %s
                OR email LIKE %s
                OR mobile LIKE %s
            )
            ORDER BY id DESC
            """,
            (search_value, search_value, search_value)
        )

        users = cursor.fetchall()

        return {
            "success": True,
            "total": len(users),
            "users": users
        }

    except HTTPException:
        raise

    except Exception as error:
        print("MANAGE USERS ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch users"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
