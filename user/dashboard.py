
from pathlib import Path
import hashlib
from urllib.parse import urlparse

from pydantic import BaseModel
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from url_detector import check_url
from fake_url import get_db_connection


# ============================================================
# FASTAPI ROUTER
# ============================================================

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "Templates")
)


# ============================================================
# CHECK USER LOGIN
# ============================================================

def get_logged_in_user(request: Request):

    user_id = request.session.get("user_id")

    if not user_id:
        return None

    return user_id


# ============================================================
# DASHBOARD PAGE
# ============================================================

@router.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):

    user_id = get_logged_in_user(request)

    if user_id is None:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    username = request.session.get("username", "User")

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "username": username
        }
    )


# ============================================================
# URL REQUEST MODEL
# ============================================================

class URLRequest(BaseModel):
    url: str


# ============================================================
# CHECK URL AND SAVE RESULT
# ============================================================

@router.post("/check-url")
def check_website_url(
    request: Request,
    url_data: URLRequest
):

    user_id = get_logged_in_user(request)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )

    url = url_data.url.strip()

    if not url:
        raise HTTPException(
            status_code=400,
            detail="Please enter a URL"
        )

    if "://" not in url:
        url = "https://" + url

    parsed_url = urlparse(url)
    domain = parsed_url.hostname

    if not domain:
       result = check_url(url)
    else:
     result = check_url(url)

    result = check_url(url)

    print("DASHBOARD URL:", url)
    print("DASHBOARD RESULT:", result)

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

        reason = ", ".join(result["reasons"])

        cursor.execute(
            """
            INSERT INTO url_scans
            (
                user_id,
                url,
                domain,
                status,
                risk_score,
                reason
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                url,
                domain,
                result["status"],
                result["score"],
                reason
            )
        )

        connection.commit()

        return {
            "status": result["status"],
            "score": result["score"],
            "reasons": result["reasons"]
        }

    except HTTPException:
        raise

    except Exception as error:

        print("URL CHECK ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to check URL"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# DASHBOARD STATISTICS
# ============================================================

@router.get("/stats")
def dashboard_stats(request: Request):

    user_id = get_logged_in_user(request)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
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

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total,

                SUM(CASE
                    WHEN status = 'Safe' THEN 1
                    ELSE 0
                END) AS safe,

                SUM(CASE
                    WHEN status = 'Suspicious' THEN 1
                    ELSE 0
                END) AS suspicious,

                SUM(CASE
                    WHEN status = 'Fake' THEN 1
                    ELSE 0
                END) AS fake

            FROM url_scans
            WHERE user_id = %s
            """,
            (user_id,)
        )

        result = cursor.fetchone()

        return {
            "total": result["total"] or 0,
            "safe": result["safe"] or 0,
            "suspicious": result["suspicious"] or 0,
            "fake": result["fake"] or 0
        }

    except Exception as error:

        print("DASHBOARD STATS ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load dashboard statistics"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# USER URL HISTORY
# ============================================================

@router.get("/history")
def dashboard_history(request: Request):

    user_id = get_logged_in_user(request)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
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

        cursor.execute(
            """
            SELECT
                id,
                url,
                domain,
                status,
                risk_score,
                reason,
                checked_at
            FROM url_scans
            WHERE user_id = %s
            ORDER BY checked_at DESC
            LIMIT 5
            """,
            (user_id,)
        )

        return cursor.fetchall()

    except Exception as error:

        print("DASHBOARD HISTORY ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load URL history"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
            
# ============================================================
# ALL USER URL HISTORY
# ============================================================


# ============================================================
# ALL USER URL HISTORY PAGE
# ============================================================

@router.get("/all-history", response_class=HTMLResponse)
def all_history_page(request: Request):

    user_id = get_logged_in_user(request)

    if user_id is None:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    username = request.session.get("username", "User")

    return templates.TemplateResponse(
        request=request,
        name="user_url_history.html",
        context={
            "username": username
        }
    )


# ============================================================
# ALL USER URL HISTORY DATA API
# ============================================================

@router.get("/all-history-data")
def all_dashboard_history(request: Request):

    user_id = get_logged_in_user(request)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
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

        cursor.execute(
            """
            SELECT
                id,
                url,
                domain,
                status,
                risk_score,
                reason,
                checked_at
            FROM url_scans
            WHERE user_id = %s
            ORDER BY checked_at DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()

    except Exception as error:

        print("ALL HISTORY ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load all URL history"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# PROFILE REQUEST MODEL
# ============================================================

class ProfileRequest(BaseModel):
    username: str
    email: str
    mobile: str


# ============================================================
# CHANGE PASSWORD REQUEST MODEL
# ============================================================

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str
    confirm_password: str


# ============================================================
# GET LOGGED-IN USER PROFILE
# ============================================================

@router.get("/profile")
def get_user_profile(request: Request):

    user_id = get_logged_in_user(request)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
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

        cursor.execute(
            """
            SELECT username, email, mobile
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User details not found"
            )

        return user

    except HTTPException:
        raise

    except Exception as error:

        print("PROFILE FETCH ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load profile"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# UPDATE USER PROFILE
# ============================================================

@router.put("/profile")
def update_user_profile(
    request: Request,
    profile: ProfileRequest
):

    user_id = get_logged_in_user(request)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )

    username = profile.username.strip()
    email = profile.email.strip()
    mobile = profile.mobile.strip()

    if not username or not email or not mobile:
        raise HTTPException(
            status_code=400,
            detail="All fields are required"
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

        cursor.execute(
            """
            UPDATE users
            SET username = %s,
                email = %s,
                mobile = %s
            WHERE id = %s
            """,
            (username, email, mobile, user_id)
        )

        connection.commit()

        if cursor.rowcount == 0:

            cursor.execute(
                "SELECT id FROM users WHERE id = %s",
                (user_id,)
            )

            if cursor.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="User not found"
                )

        request.session["username"] = username

        return {
            "success": True,
            "message": "Profile updated successfully"
        }

    except HTTPException:
        raise

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print("PROFILE UPDATE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to update profile"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# CHANGE USER PASSWORD
# ============================================================

@router.put("/change-password")
def change_user_password(
    request: Request,
    data: ChangePasswordRequest
):

    user_id = get_logged_in_user(request)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Please login first"
        )

    current_password = data.current_password
    new_password = data.new_password
    confirm_password = data.confirm_password

    if not current_password or not new_password or not confirm_password:
        raise HTTPException(
            status_code=400,
            detail="All password fields are required"
        )

    if new_password != confirm_password:
        raise HTTPException(
            status_code=400,
            detail="New password and confirm password do not match"
        )

    if len(new_password) < 8:
        raise HTTPException(
            status_code=400,
            detail="New password must contain at least 8 characters"
        )

    if current_password == new_password:
        raise HTTPException(
            status_code=400,
            detail="New password must be different from current password"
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

        cursor.execute(
            """
            SELECT password, user_type
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        # Only normal user accounts can use this feature.
        if user["user_type"] != "user":
          raise HTTPException(
        status_code=403,
        detail="Password change is available only for user accounts"
    )

        current_hash = hashlib.sha256(
            current_password.encode("utf-8")
        ).hexdigest()

        if current_hash != user["password"]:
            raise HTTPException(
                status_code=400,
                detail="Current password is incorrect"
            )

        new_hash = hashlib.sha256(
            new_password.encode("utf-8")
        ).hexdigest()

        cursor.execute(
              """
              INSERT INTO password_change_history (user_id, change_type)
               VALUES (%s, %s)
            """,
              (user_id, "Change Password")
        )

        connection.commit()

        return {
            "success": True,
            "message": "Password changed successfully"
        }

    except HTTPException:
        raise

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print("CHANGE PASSWORD ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to change password"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# LOGOUT
# ============================================================

@router.get("/logout")
async def logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/",
        status_code=303
    )
