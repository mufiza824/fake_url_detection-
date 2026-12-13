
from pathlib import Path
import hashlib
import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from fake_url import get_db_connection
from email_config import send_otp_email

router = APIRouter()


class EmailRequest(BaseModel):
    email: EmailStr


class OTPRequest(BaseModel):
    email: EmailStr
    otp: str


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    new_password: str
    confirm_password: str


def hash_value(value):
    return hashlib.sha256(value.encode()).hexdigest()


# ==========================================
# SEND OTP
# ==========================================

@router.post("/forgot-password/send-otp")
def send_otp(data: EmailRequest):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT id, email FROM users WHERE email=%s AND user_type='user'",
            (data.email,)
        )
        user = cursor.fetchone()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="Email address not found."
            )

        otp = str(secrets.randbelow(900000) + 100000)
        otp_hash = hash_value(otp)
        expiry = datetime.now() + timedelta(minutes=5)
        cursor.execute(
            "UPDATE password_reset_otp SET is_used=1 WHERE user_id=%s",
             (user["id"],)
        )

        cursor.execute(
            """
            INSERT INTO password_reset_otp
            (user_id, otp_hash, expires_at, attempts, is_verified, created_at)
            VALUES (%s, %s, %s, 0, 0, NOW())
            """,
            (user["id"], otp_hash, expiry)
        )

        connection.commit()

        try:
            send_otp_email(data.email, otp)
        except Exception:
            cursor.execute(
                "DELETE FROM password_reset_otp WHERE user_id=%s",
                (user["id"],)
            )
            connection.commit()
            raise HTTPException(
                status_code=500,
                detail="Unable to send OTP email. Please check email settings."
            )

        return {"message": "OTP sent successfully to your email."}

    finally:
        cursor.close()
        connection.close()


# ==========================================
# VERIFY OTP
# ==========================================

@router.post("/forgot-password/verify-otp")
def verify_otp(data: OTPRequest):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT p.*, u.id AS uid
            FROM password_reset_otp p
            JOIN users u ON p.user_id = u.id
            WHERE u.email=%s AND u.user_type='user'
            ORDER BY p.id DESC LIMIT 1
            """,
            (data.email,)
        )

        record = cursor.fetchone()

        if not record:
            raise HTTPException(status_code=400, detail="Please request an OTP first.")

        if record["expires_at"] < datetime.now():
            raise HTTPException(status_code=400, detail="OTP has expired. Please request a new one.")

        if record["is_used"]:
          raise HTTPException(
        status_code=400,
        detail="This OTP has already been used."
    )

        if record["is_verified"]:
            return {"message": "OTP already verified."}

        if record["attempts"] >= 3:
            raise HTTPException(status_code=400, detail="Maximum attempts reached. Request a new OTP.")

        if hash_value(data.otp) != record["otp_hash"]:
            cursor.execute(
                "UPDATE password_reset_otp SET attempts=attempts+1 WHERE id=%s",
                (record["id"],)
            )
            connection.commit()
            raise HTTPException(status_code=400, detail="Invalid OTP.")

        cursor.execute(
            "UPDATE password_reset_otp SET is_verified=1 WHERE id=%s",
            (record["id"],)
        )
        connection.commit()

        return {"message": "OTP verified successfully."}

    finally:
        cursor.close()
        connection.close()


# ==========================================
# RESET PASSWORD
# ==========================================

@router.post("/forgot-password/reset-password")
def reset_password(data: ResetPasswordRequest):

    if len(data.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")

    if data.new_password != data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match.")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT p.*
            FROM password_reset_otp p
            JOIN users u ON p.user_id = u.id
            WHERE u.email=%s AND u.user_type='user'
            ORDER BY p.id DESC LIMIT 1
            """,
            (data.email,)
        )

        record = cursor.fetchone()

        if not record or not record["is_verified"]:
            raise HTTPException(status_code=400, detail="Please verify your OTP first.")

        if record["expires_at"] < datetime.now():
            raise HTTPException(status_code=400, detail="OTP has expired. Please request a new one.")

        new_hash = hash_value(data.new_password)

        cursor.execute(
            "UPDATE users SET password=%s WHERE id=%s AND user_type='user'",
            (new_hash, record["user_id"])
        )
        cursor.execute(
            """
            INSERT INTO password_change_history (user_id, change_type)
            VALUES (%s, %s)
            """,
    (record["user_id"], "Forgot Password (OTP)")
)
        cursor.execute(
            "UPDATE password_reset_otp SET is_used=1 WHERE id=%s",
             (record["id"],)
        )

        connection.commit()

        return {"message": "Password reset successfully. Please login."}

    finally:
        cursor.close()
        connection.close()
