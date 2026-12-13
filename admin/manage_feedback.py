
from pathlib import Path

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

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
    return request.session.get("admin_logged_in") is True


# ==========================================
# MANAGE FEEDBACK PAGE
# ==========================================

@router.get("/admin/manage-feedback")
def manage_feedback_page(request: Request):

    if not check_admin(request):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="manage_feedback.html",
        context={
                "active_page": "manage_feedback"

        }
    )


# ==========================================
# GET ALL USER FEEDBACK
# ==========================================

@router.get("/admin/api/manage-feedback")
def get_all_feedback(
    request: Request,
    search: str = ""
):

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

        search_value = f"%{search.strip()}%"

        cursor.execute(
            """
            SELECT
                f.id,
                f.user_id,
                u.username,
                f.rating,
                f.message,
                f.created_at
            FROM feedback f
            LEFT JOIN users u
                ON f.user_id = u.id
            WHERE
                u.username LIKE %s
                OR f.message LIKE %s
                OR CAST(f.rating AS CHAR) LIKE %s
            ORDER BY f.created_at DESC
            """,
            (
                search_value,
                search_value,
                search_value
            )
        )

        feedbacks = cursor.fetchall()

        return {
            "success": True,
            "total": len(feedbacks),
            "feedbacks": feedbacks
        }

    except HTTPException:
        raise

    except Exception as error:
        print("MANAGE FEEDBACK ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch feedback"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
