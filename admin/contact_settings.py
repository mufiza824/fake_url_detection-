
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
# CONTACT SETTINGS PAGE
# ==========================================

@router.get("/admin/contact-settings")
def contact_settings_page(request: Request):

    if not check_admin(request):
        return RedirectResponse(
            url="/login",
            status_code=303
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
            SELECT id, owner_name, email, phone
            FROM contact_settings
            ORDER BY id
            LIMIT 1
        """)

        contact = cursor.fetchone()

        return templates.TemplateResponse(
            request=request,
            name="contact_settings.html",
            context={
                "active_page": "contact_settings",
                "contact": contact
            }
        )

    except HTTPException:
        raise

    except Exception as error:
        print("CONTACT SETTINGS PAGE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load contact settings"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# UPDATE CONTACT SETTINGS
# ==========================================

@router.post("/admin/contact-settings/update")
async def update_contact_settings(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    form = await request.form()

    owner_name = str(form.get("owner_name", "")).strip()
    email = str(form.get("email", "")).strip()
    phone = str(form.get("phone", "")).strip()

    # EMPTY FIELD VALIDATION
    if not owner_name or not email or not phone:
        raise HTTPException(
            status_code=400,
            detail="All fields are required"
        )

    # PHONE VALIDATION
    if not phone.isdigit() or len(phone) != 10:
        return RedirectResponse(
            url="/admin/contact-settings?error=phone",
            status_code=303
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

        cursor = connection.cursor()

        cursor.execute("""
            SELECT id
            FROM contact_settings
            ORDER BY id
            LIMIT 1
        """)

        record = cursor.fetchone()

        if record is None:
            raise HTTPException(
                status_code=404,
                detail="Contact settings record not found"
            )

        cursor.execute("""
            UPDATE contact_settings
            SET owner_name = %s,
                email = %s,
                phone = %s
            WHERE id = %s
        """, (owner_name, email, phone, record[0]))

        connection.commit()

        return RedirectResponse(
            url="/admin/contact-settings?success=1",
            status_code=303
        )

    except HTTPException:
        raise

    except Exception as error:
        print("CONTACT SETTINGS UPDATE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to update contact settings"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
