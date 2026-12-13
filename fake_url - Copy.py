import mysql.connector
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from mysql.connector import Error
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
# ============================================================
# FASTAPI APPLICATION

app = FastAPI(
    title="Fake URL Detection",
    description="Fake URL Detection Project",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key="change-this-to-a-long-random-secret"
)
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "Templates"))

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)
@app.get("/favicon.ico")
def favicon():
    return FileResponse(BASE_DIR / "static" / "favicon.ico")

# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="fake_url"
        )

        if connection.is_connected():
            return connection

        connection.close()
        return None

    except Error as e:
        print("MySQL Database Connection Failed:", e)
        return None

# ============================================================
# HOME ROUTE
# ============================================================

@app.get("/")
def home(request: Request):

    connection = get_db_connection()
    contact = None

    if connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT owner_name, email, phone
            FROM contact_settings
            LIMIT 1
        """)

        contact = cursor.fetchone()

        cursor.close()
        connection.close()

    return templates.TemplateResponse(
        request=request,
        name="Home.html",
        context={
            "logged_in": bool(request.session.get("user_id")),
            "contact": contact
        }
    )
# LOGIN ROUTER
from user.login import router as login_router

app.include_router(login_router)


from user.register import router as register_router
app.include_router(register_router)




from user.dashboard import router as dashboard_router
app.include_router(dashboard_router)

from user.forget_password import router as forget_password_router

app.include_router(forget_password_router)

from admin.admin_dashboard import router as admin_dashboard_router

app.include_router(admin_dashboard_router)

from admin.manage_users import router as manage_users_router
app.include_router(manage_users_router)

from admin.scan_history import router as scan_history_router
app.include_router(scan_history_router)

from admin.manage_feedback import router as manage_feedback_router
app.include_router(manage_feedback_router)

from admin.contact_settings import router as contact_settings_router
app.include_router(contact_settings_router)

from admin.password_history import router as password_history_router
app.include_router(password_history_router)

from admin.admin_settings import create_admin_notification
# ============================================================
# USER FEEDBACK ROUTE
# ============================================================

from fastapi import HTTPException
from pydantic import BaseModel


class FeedbackData(BaseModel):
    rating: int
    message: str


@app.post("/submit-feedback")
def submit_feedback(data: FeedbackData, request: Request):

    # CHECK USER LOGIN
    user_id = request.session.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Please login to submit feedback."
        )

    # VALIDATE RATING
    if data.rating < 1 or data.rating > 5:
        raise HTTPException(
            status_code=400,
            detail="Please select a valid star rating."
        )

    # VALIDATE MESSAGE
    message = data.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Please enter your feedback."
        )

    connection = get_db_connection()

    if connection is None:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed."
        )

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO feedback (user_id, rating, message)
            VALUES (%s, %s, %s)
            """,
            (user_id, data.rating, message)
        )

        connection.commit()
        feedback_id = cursor.lastrowid

        create_admin_notification(
         "feedback",
         "New Feedback Received",
         f"A user submitted new feedback. Rating: {data.rating}/5.",
         feedback_id
)

        return {
            "status": "success",
            "message": "Thank you! Your feedback has been submitted successfully."
        }

    except Error as e:
        connection.rollback()
        print("Feedback Save Error:", e)

        raise HTTPException(
            status_code=500,
            detail="Unable to save feedback."
        )

    finally:
        if cursor:
            cursor.close()

        connection.close()


# ============================================================
# DATABASE TEST ROUTE
# ============================================================

@app.get("/db-test")
def database_test():
    connection = get_db_connection()

    if connection is None:
        return {
            "status": "failed",
            "message": "MySQL Database Connection Failed"
        }

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")
        database_name = cursor.fetchone()[0]

        return {
            "status": "success",
            "message": "MySQL Database Connected Successfully!",
            "database": database_name
        }

    except Error as e:
        return {
            "status": "failed",
            "message": str(e)
        }

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
