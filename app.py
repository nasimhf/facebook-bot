import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # ✅ حل مشكلة الاتصال من الموقع

# ----------------- STORAGE -----------------

STORAGE_DIR = "temp_storage"
if not os.path.exists(STORAGE_DIR):
    os.makedirs(STORAGE_DIR)

def get_user_file(user_id):
    return os.path.join(STORAGE_DIR, f"token_{user_id}.txt")

def save_email(user_id, email):
    with open(get_user_file(user_id), 'w') as f:
        f.write(email)

def get_email(user_id):
    try:
        with open(get_user_file(user_id), 'r') as f:
            return f.read().strip()
    except:
        return None

def delete_user_data(user_id):
    try:
        os.remove(get_user_file(user_id))
        return True
    except:
        return False

# ----------------- TEMP EMAIL API -----------------

def create_temp_email():
    url = "https://api.internal.temp-mail.io/api/v3/email/new"
    data = {"name": "user", "domain": "greencafe24.com"}
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            return response.json().get("email")
    except:
        pass

    return None

def get_temp_messages(email):
    url = f"https://api.internal.temp-mail.io/api/v3/email/{email}/messages"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
    except:
        pass

    return []

# ----------------- ROUTES -----------------

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "API يعمل",
        "endpoints": ["/gen", "/get", "/delete"]
    })

# -------- GENERATE EMAIL --------

@app.route("/gen", methods=["POST"])
def gen():
    data = request.get_json()

    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"error": "missing user_id"}), 400

    email = create_temp_email()

    if email:
        save_email(user_id, email)
        return jsonify({
            "success": True,
            "email": email,
            "message": "✅ تم إنشاء بريدك"
        })

    return jsonify({"success": False, "error": "فشل الإنشاء"}), 500

# -------- GET MESSAGES --------

@app.route("/get", methods=["POST"])
def get():
    data = request.get_json()

    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"error": "missing user_id"}), 400

    email = get_email(user_id)

    if not email:
        return jsonify({
            "success": False,
            "error": "لا يوجد بريد، استخدم /gen أولاً"
        }), 404

    messages = get_temp_messages(email)

    formatted = []
    for msg in messages:
        formatted.append({
            "subject": msg.get("subject", "بدون موضوع"),
            "body": msg.get("body_text", ""),
            "from": msg.get("from", "غير معروف"),
            "date": msg.get("date", "")
        })

    return jsonify({
        "success": True,
        "messages": formatted
    })

# -------- DELETE --------

@app.route("/delete", methods=["POST"])
def delete():
    data = request.get_json()

    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"error": "missing user_id"}), 400

    if delete_user_data(user_id):
        return jsonify({
            "success": True,
            "message": "تم حذف البيانات"
        })

    return jsonify({"success": False, "error": "لا يوجد حساب"}), 404


# ----------------- RUN -----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
