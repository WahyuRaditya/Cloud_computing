import os
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
import boto3
from botocore.exceptions import BotoCoreError, ClientError

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        port=int(os.environ.get("DB_PORT", 5432)),
        user=os.environ.get("DB_USER", "hotel_admin"),
        password=os.environ.get("DB_PASSWORD", "hotel_pass_aman"),
        dbname=os.environ.get("DB_NAME", "hotel_db"),
    )


def init_db():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS reservations (
                    id SERIAL PRIMARY KEY,
                    guest_name VARCHAR(120) NOT NULL,
                    room_number VARCHAR(20) NOT NULL,
                    check_in DATE NOT NULL,
                    check_out DATE NOT NULL,
                    s3_receipt_key VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
        conn.commit()
    finally:
        conn.close()


def upload_receipt_to_s3(reservation_id: int, payload: dict) -> str | None:
    """Mengunggah bukti reservasi ke S3 menggunakan IAM Role (tanpa hardcoded keys)."""
    bucket_name = os.environ.get("S3_BUCKET_NAME", "").strip()
    if not bucket_name:
        return None
    region = os.environ.get("AWS_REGION", "ap-southeast-1")
    # boto3 otomatis mengambil kredensial sementara dari EC2 Instance Profile / IAM Role
    s3_client = boto3.client("s3", region_name=region)
    object_key = f"reservations/receipt-{reservation_id}.json"
    try:
        s3_client.put_object(
            Bucket=bucket_name,
            Key=object_key,
            Body=json.dumps(payload, default=str),
            ContentType="application/json",
        )
        return object_key
    except (BotoCoreError, ClientError) as exc:
        app.logger.warning("Gagal mengunggah ke S3: %s", exc)
        return None


@app.route("/api/health", methods=["GET"])
def health():
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
        conn.close()
        return jsonify({"status": "healthy", "timestamp": datetime.utcnow().isoformat()}), 200
    except Exception as exc:
        return jsonify({"status": "unhealthy", "error": str(exc)}), 500


@app.route("/api/rooms", methods=["GET"])
def list_rooms():
    rooms = [
        {"room_number": "101", "type": "Standard Twin", "price_per_night": 450000},
        {"room_number": "102", "type": "Deluxe Queen", "price_per_night": 650000},
        {"room_number": "201", "type": "Executive Suite", "price_per_night": 1150000},
    ]
    return jsonify(rooms), 200


@app.route("/api/reservations", methods=["GET"])
def get_reservations():
    init_db()
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM reservations ORDER BY id DESC;")
            rows = cur.fetchall()
        return jsonify(rows), 200
    finally:
        conn.close()


@app.route("/api/reservations", methods=["POST"])
def create_reservation():
    init_db()
    data = request.get_json(silent=True) or {}
    required = ("guest_name", "room_number", "check_in", "check_out")
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({"error": f"Field wajib kosong: {', '.join(missing)}"}), 400

    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO reservations (guest_name, room_number, check_in, check_out)
                VALUES (%s, %s, %s, %s)
                RETURNING id, guest_name, room_number, check_in, check_out, created_at;
                """,
                (data["guest_name"], data["room_number"], data["check_in"], data["check_out"]),
            )
            record = dict(cur.fetchone())
            s3_key = upload_receipt_to_s3(record["id"], record)
            if s3_key:
                cur.execute(
                    "UPDATE reservations SET s3_receipt_key = %s WHERE id = %s;",
                    (s3_key, record["id"]),
                )
                record["s3_receipt_key"] = s3_key
        conn.commit()
        return jsonify(record), 201
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
