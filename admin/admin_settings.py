
# ==========================================
# CREATE ADMIN NOTIFICATION
# ==========================================

def create_admin_notification(
    notification_type,
    title,
    message,
    related_id=None
):

    connection = None
    cursor = None

    try:
        # Import inside function to avoid circular import
        from fake_url import get_db_connection

        connection = get_db_connection()

        if connection is None:
            return

        if notification_type == "new_user":
            setting_column = "user_notifications"

        elif notification_type == "feedback":
            setting_column = "feedback_notifications"

        else:
            return

        cursor = connection.cursor()

        query = f"""
            SELECT u.id
            FROM users u
            INNER JOIN admin_settings s
                ON u.id = s.admin_id
            WHERE u.user_type = 'admin'
            AND s.{setting_column} = 1
        """

        cursor.execute(query)
        admins = cursor.fetchall()

        for admin in admins:
            cursor.execute("""
                INSERT INTO admin_notifications
                (admin_id, notification_type, title, message, related_id)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                admin[0],
                notification_type,
                title,
                message,
                related_id
            ))

        connection.commit()

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("ADMIN NOTIFICATION ERROR:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
