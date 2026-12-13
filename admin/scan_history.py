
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
# SCAN HISTORY PAGE
# ==========================================

@router.get("/admin/scan-history")
def scan_history_page(request: Request):

    if not check_admin(request):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="scan_history.html",
        context={
                "active_page": "scan_history"

        }
    )


# ==========================================
# GET ALL SCAN HISTORY
# ==========================================

@router.get("/admin/api/scan-history")
def get_scan_history(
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
                id AS scan_id,
                user_id,
                url,
                domain,
                status,
                risk_score,
                reason,
                checked_at 
            FROM url_scans
            WHERE
                CAST(user_id AS CHAR) LIKE %s
                OR url LIKE %s
                OR domain LIKE %s
                OR status LIKE %s
                OR reason LIKE %s
            ORDER BY checked_at  DESC
            """,
            (
                search_value,
                search_value,
                search_value,
                search_value,
                search_value
            )
        )

        scans = cursor.fetchall()

        return {
            "success": True,
            "total": len(scans),
            "scans": scans
        }

    except HTTPException:
        raise

    except Exception as error:
        print("SCAN HISTORY ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch scan history"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
