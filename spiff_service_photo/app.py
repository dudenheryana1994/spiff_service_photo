from flask import Flask, request, jsonify
import psycopg2
import base64
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# =========================
# DB CONNECTIONS
# =========================
def get_cam_db():
    return psycopg2.connect(
        host=os.getenv("CAM_DB_HOST"),
        port=os.getenv("CAM_DB_PORT"),
        dbname=os.getenv("CAM_DB_NAME"),
        user=os.getenv("CAM_DB_USER"),
        password=os.getenv("CAM_DB_PASSWORD")
    )

# =========================
# ROOT (ANTI TIMEOUT)
# =========================
@app.route("/", methods=["GET"])
def index():
    return {
        "service": "spiff_service_photo",
        "status": "running"
    }

@app.route("/", methods=["GET"])
def root():
    return jsonify({
        "service": "spiff_service_photo",
        "status": "running"
    })

# =========================
# HEALTH CHECK
# =========================
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

# =========================
# SERVICE TASK
# =========================
@app.route("/v1/do/memotret_housekeeper", methods=["POST"])
def memotret_housekeeper():
    payload = request.json or {}

    # 1️⃣ Ambil hash dari Spiff (hash == photo_id)
    try:
        photo_id = payload["spiff__task_data"]["hash"]
    except KeyError:
        return jsonify({
            "success": False,
            "error": "hash not provided"
        }), 400

    # =========================
    # 2️⃣ Ambil photo_data dari DB camunda_db
    # =========================
    try:
        cam_conn = get_cam_db()
        cam_cur = cam_conn.cursor()

        cam_cur.execute("""
            SELECT photo_data
            FROM photo_captures
            WHERE id = %s
        """, (photo_id,))

        row = cam_cur.fetchone()
        cam_cur.close()
        cam_conn.close()

        if not row or not row[0]:
            return jsonify({
                "success": False,
                "photo_exists": False,
                "photo_id": photo_id
            })

        photo_bytes = row[0]

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"CAM DB error: {str(e)}"
        }), 500

    # =========================
    # 3️⃣ BYTEA → Base64
    # =========================
    photo_base64 = base64.b64encode(photo_bytes).decode("utf-8")

    # =========================
    # 4️⃣ Return ke Spiff
    # =========================
    return jsonify({
        "success": True,
        "photo_exists": True,
        "photo_id": photo_id,
        "photo_base64": photo_base64
    })
