import mysql.connector
from mysql.connector import Error
from fastapi import HTTPException
from dotenv import load_dotenv
import os
from typing import Any, Mapping, Dict, cast
from datetime import date, datetime

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "rootpassword"),
    "database": os.getenv("DB_NAME", "VoiceEnabledCustomerServiceAgent")
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if not connection or not connection.is_connected():
            raise HTTPException(status_code=500, detail="Database connection not established")
        return connection
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

async def fetch_order_status(order_number: str) -> Dict[str, Any]:
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = "SELECT order_id, status, tracking_number, order_date FROM Orders WHERE order_id = %s"
        cursor.execute(query, (order_number,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail=f"Order #{order_number} not found")

        row = cast(Mapping[str, Any], result)

        order_date_val = row.get("order_date")
        if isinstance(order_date_val, (date, datetime)):
            order_date_str = order_date_val.strftime("%Y-%m-%d")
        else:
            order_date_str = str(order_date_val or "")

        return {
            "order_id": row["order_id"],
            "status": row["status"],
            "tracking_number": row["tracking_number"],
            "order_date": order_date_str
        }
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
