from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
import mysql.connector

from fake_url import get_db_connection


# ==================================================
# ROUTER AND TEMPLATE PATH
# ==================================================

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "Templates")
)


# ==================================================
# ADMIN LOGIN CHECK
# ==================================================

def check_admin(request: Request):

    if not request.session.get("admin_logged_in"):
        return False

    return True


# ==================================================
# ADMIN DASHBOARD PAGE
# ==================================================
@router.get("/admin/dashboard")
def admin_dashboard(request: Request):

    if not check_admin(request):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    connection = None
    cursor = None

    try:
        admin_id = request.session.get("admin_id")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT username
            FROM users
            WHERE id = %s
            AND LOWER(TRIM(user_type)) = 'admin'
        """, (admin_id,))

        admin = cursor.fetchone()

        if not admin:
            return RedirectResponse(
                url="/login",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="admin_dashboard.html",
            context={
                "admin_username": admin["username"],
                "active_page": "dashboard"
   
            }
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

# ==================================================
# DASHBOARD STATISTICS API
# ==================================================

@router.get("/admin/api/dashboard")
def get_admin_dashboard(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Total registered users
        cursor.execute("""
            SELECT COUNT(*) AS total_users
            FROM users
            WHERE LOWER(TRIM(user_type)) = 'user'
        """)

        total_users = cursor.fetchone()["total_users"]

        # URL scan statistics
        cursor.execute("""
            SELECT
                COUNT(*) AS total_urls,

                SUM(
                    CASE
                        WHEN LOWER(TRIM(status)) = 'safe'
                        THEN 1 ELSE 0
                    END
                ) AS safe_urls,

                SUM(
                    CASE
                        WHEN LOWER(TRIM(status)) = 'suspicious'
                        THEN 1 ELSE 0
                    END
                ) AS suspicious_urls,

                SUM(
                    CASE
                        WHEN LOWER(TRIM(status)) = 'fake'
                        THEN 1 ELSE 0
                    END
                ) AS fake_urls

            FROM url_scans
        """)

        stats = cursor.fetchone()

        return {
            "total_users": total_users,
            "total_urls": stats["total_urls"] or 0,
            "safe_urls": stats["safe_urls"] or 0,
            "suspicious_urls": stats["suspicious_urls"] or 0,
            "fake_urls": stats["fake_urls"] or 0
        }

    except mysql.connector.Error as error:

        print("ADMIN DASHBOARD DATABASE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load dashboard statistics"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# ==================================================
# RECENT USERS API
# ==================================================

@router.get("/admin/api/users")
def get_admin_users(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                username,
                email,
                mobile,
                user_type
            FROM users
            WHERE LOWER(TRIM(user_type)) = 'user'
            ORDER BY id DESC
            LIMIT 10
        """)

        users = cursor.fetchall()

        return users

    except mysql.connector.Error as error:

        print("ADMIN USERS DATABASE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load registered users"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# ==================================================
# ADMIN PROFILE API
# ==================================================

@router.get("/admin/api/profile")
def get_admin_profile(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    admin_id = request.session.get("admin_id")

    if not admin_id:
        raise HTTPException(
            status_code=401,
            detail="Admin ID not found"
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT username, mobile, email
            FROM users
            WHERE id = %s
            AND LOWER(TRIM(user_type)) = 'admin'
        """, (admin_id,))

        admin = cursor.fetchone()

        if admin is None:
            raise HTTPException(
                status_code=404,
                detail="Admin profile not found"
            )

        return {
            "username": admin["username"],
            "mobile": admin["mobile"],
            "email": admin["email"]
        }

    except HTTPException:
        raise

    except mysql.connector.Error as error:

        print("ADMIN PROFILE DATABASE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to load admin profile"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

# ==================================================
# UPDATE ADMIN PROFILE API
# ==================================================

@router.put("/admin/api/profile")
async def update_admin_profile(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    admin_id = request.session.get("admin_id")

    if not admin_id:
        raise HTTPException(
            status_code=401,
            detail="Admin ID not found"
        )

    try:
        data = await request.json()

        username = str(data.get("username", "")).strip()
        mobile = str(data.get("mobile", "")).strip()
        email = str(data.get("email", "")).strip()

        if not username or not mobile or not email:
            raise HTTPException(
                status_code=400,
                detail="All fields are required"
            )

        if not mobile.isdigit() or len(mobile) != 10:
            raise HTTPException(
                status_code=400,
                detail="Enter a valid 10-digit mobile number"
            )

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE users
                SET username = %s,
                    mobile = %s,
                    email = %s
                WHERE id = %s
                AND LOWER(TRIM(user_type)) = 'admin'
            """, (username, mobile, email, admin_id))

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Admin profile not found"
                )

            connection.commit()

            request.session["admin_username"] = username

            return {
                "success": True,
                "message": "Admin profile updated successfully",
                "username": username,
                "mobile": mobile,
                "email": email
            }

        except HTTPException:
            if connection is not None:
                connection.rollback()
            raise

        except mysql.connector.Error as error:
            if connection is not None:
                connection.rollback()

            print("ADMIN PROFILE UPDATE ERROR:", error)

            raise HTTPException(
                status_code=500,
                detail="Unable to update admin profile"
            )

        finally:
            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()

    except HTTPException:
        raise

    except Exception as error:
        print("ADMIN PROFILE REQUEST ERROR:", error)

        raise HTTPException(
            status_code=400,
            detail="Invalid profile data"
        )
    
# ==================================================
# CHANGE ADMIN PASSWORD API
# ==================================================

@router.post("/admin/api/change-password")
async def change_admin_password(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    admin_id = request.session.get("admin_id")

    if not admin_id:
        raise HTTPException(
            status_code=401,
            detail="Admin ID not found"
        )

    connection = None
    cursor = None

    try:
        data = await request.json()

        current_password = str(
            data.get("current_password", "")
        )

        new_password = str(
            data.get("new_password", "")
        )

        if not current_password or not new_password:
            raise HTTPException(
                status_code=400,
                detail="All password fields are required"
            )

        if len(new_password) < 8 or len(new_password) > 64:
            raise HTTPException(
                status_code=400,
                detail="Password must be between 8 and 64 characters"
            )

        if current_password == new_password:
            raise HTTPException(
                status_code=400,
                detail="New password must be different from current password"
            )

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT password
            FROM users
            WHERE id = %s
            AND LOWER(TRIM(user_type)) = 'admin'
        """, (admin_id,))

        admin = cursor.fetchone()

        if not admin:
            raise HTTPException(
                status_code=404,
                detail="Admin account not found"
            )

        if admin[0] != current_password:
            raise HTTPException(
                status_code=400,
                detail="Current password is incorrect"
            )

        cursor.execute("""
            UPDATE users
            SET password = %s
            WHERE id = %s
            AND LOWER(TRIM(user_type)) = 'admin'
        """, (new_password, admin_id))

        connection.commit()

        return {
            "success": True,
            "message": "Password updated successfully"
        }

    except HTTPException:
        if connection is not None:
            connection.rollback()
        raise

    except mysql.connector.Error as error:
        if connection is not None:
            connection.rollback()

        print("ADMIN PASSWORD UPDATE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to update password"
        )

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("ADMIN PASSWORD ERROR:", error)

        raise HTTPException(
            status_code=400,
            detail="Invalid password data"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
            # ==================================================
# ADMIN SETTINGS PAGE
# ==================================================

@router.get("/admin/settings")
def admin_settings(request: Request):

    if not check_admin(request):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    connection = None
    cursor = None

    try:
        admin_id = request.session.get("admin_id")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM admin_settings
            WHERE admin_id = %s
        """, (admin_id,))

        settings = cursor.fetchone()

        if not settings:
            cursor.execute("""
                INSERT INTO admin_settings (admin_id)
                VALUES (%s)
            """, (admin_id,))

            connection.commit()

            cursor.execute("""
                SELECT *
                FROM admin_settings
                WHERE admin_id = %s
            """, (admin_id,))

            settings = cursor.fetchone()

        return templates.TemplateResponse(
            request=request,
            name="admin_settings.html",
            context={
                "active_page": "settings",
                "settings": settings
            }
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
            
# ==================================================
# UPDATE ADMIN SETTINGS API
# ==================================================
@router.get("/admin/api/settings")
def get_admin_settings(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    admin_id = request.session.get("admin_id")

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM admin_settings
            WHERE admin_id = %s
        """, (admin_id,))

        settings = cursor.fetchone()

        if not settings:
            cursor.execute("""
                INSERT INTO admin_settings (admin_id)
                VALUES (%s)
            """, (admin_id,))

            connection.commit()

            cursor.execute("""
                SELECT *
                FROM admin_settings
                WHERE admin_id = %s
            """, (admin_id,))

            settings = cursor.fetchone()

        return settings

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

@router.put("/admin/api/settings")
async def update_admin_settings(request: Request):

    if not check_admin(request):
        raise HTTPException(
            status_code=401,
            detail="Admin login required"
        )

    admin_id = request.session.get("admin_id")

    if not admin_id:
        raise HTTPException(
            status_code=401,
            detail="Admin ID not found"
        )

    connection = None
    cursor = None

    try:
        data = await request.json()

        theme = data.get("theme")
        language = data.get("language")

        email_notifications = data.get("email_notifications")
        feedback_notifications = data.get("feedback_notifications")
        user_notifications = data.get("user_notifications")

        if theme not in ["Light", "Dark"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid theme selected"
            )

        if language not in ["English", "Hindi", "Gujarati"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid language selected"
            )

        if not all(
            isinstance(value, bool)
            for value in [
                email_notifications,
                feedback_notifications,
                user_notifications
            ]
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid notification settings"
            )

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO admin_settings (
                admin_id,
                theme,
                language,
                email_notifications,
                feedback_notifications,
                user_notifications
            )
            VALUES (%s, %s, %s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
                theme = VALUES(theme),
                language = VALUES(language),
                email_notifications = VALUES(email_notifications),
                feedback_notifications = VALUES(feedback_notifications),
                user_notifications = VALUES(user_notifications)
        """, (
            admin_id,
            theme,
            language,
            int(email_notifications),
            int(feedback_notifications),
            int(user_notifications)
        ))

        connection.commit()

        return {
            "success": True,
            "message": "Admin settings saved successfully"
        }

    except HTTPException:
        if connection is not None:
            connection.rollback()
        raise

    except mysql.connector.Error as error:
        if connection is not None:
            connection.rollback()

        print("ADMIN SETTINGS DATABASE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to save admin settings"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
         
# ============================================================
# ADMIN LOGOUT
# ============================================================

@router.get("/admin/logout")
def admin_logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303
    )

# ==========================================
# ADMIN NOTIFICATIONS PAGE
# ==========================================

@router.get("/admin/notifications")
def admin_notifications_page(request: Request):

    if not check_admin(request):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="admin_notifications.html",
        context={
            "active_page": "notifications",
            "admin_username": request.session.get(
                "admin_username", "Admin"
            )
        }
    )

# ==========================================
# ADMIN NOTIFICATIONS API
# ==========================================

@router.get("/admin/api/notifications")
def get_admin_notifications(request: Request):

    if not check_admin(request):
        raise HTTPException(status_code=401, detail="Admin login required")

    admin_id = request.session.get("admin_id")
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, notification_type, title, message,
                   related_id, is_read, created_at
            FROM admin_notifications
            WHERE admin_id = %s
            ORDER BY created_at DESC
            LIMIT 50
        """, (admin_id,))

        notifications = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*) AS unread_count
            FROM admin_notifications
            WHERE admin_id = %s AND is_read = 0
        """, (admin_id,))

        unread_count = cursor.fetchone()["unread_count"]

        return {
            "notifications": notifications,
            "unread_count": unread_count
        }

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


@router.post("/admin/api/notifications/{notification_id}/read")
def mark_notification_read(notification_id: int, request: Request):

    if not check_admin(request):
        raise HTTPException(status_code=401, detail="Admin login required")

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE admin_notifications
            SET is_read = 1
            WHERE id = %s AND admin_id = %s
        """, (notification_id, request.session.get("admin_id")))

        connection.commit()

        return {"success": True}

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


@router.post("/admin/api/notifications/read-all")
def mark_all_notifications_read(request: Request):

    if not check_admin(request):
        raise HTTPException(status_code=401, detail="Admin login required")

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE admin_notifications
            SET is_read = 1
            WHERE admin_id = %s
        """, (request.session.get("admin_id"),))

        connection.commit()

        return {"success": True}

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

