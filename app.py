import os
import requests
import datetime
import random
from flask import Flask, request, jsonify

app = Flask(__name__)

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

def create_temp_email():
    url = 'https://api.internal.temp-mail.io/api/v3/email/new'
    data = {'name': 'ahmed', 'domain': 'greencafe24.com'}
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 200:
        result = response.json()
        return result['email']
    return None

def get_temp_messages(email):
    url = f'https://api.internal.temp-mail.io/api/v3/email/{email}/messages'
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return []

@app.route('/gen', methods=['POST'])
def generate_email():
    data = request.get_json()
    user_id = data.get('user_id') or data.get('subscriber_id')
    if not user_id:
        return jsonify({"error": "missing user_id"}), 400
    email = create_temp_email()
    if email:
        save_email(user_id, email)
        return jsonify({"success": True, "email": email, "message": f"✅ تم إنشاء بريدك: {email}"})
    else:
        return jsonify({"success": False, "error": "فشل الإنشاء"}), 500

@app.route('/get', methods=['POST'])
def get_messages():
    data = request.get_json()
    user_id = data.get('user_id') or data.get('subscriber_id')
    if not user_id:
        return jsonify({"error": "missing user_id"}), 400
    email = get_email(user_id)
    if not email:
        return jsonify({"success": False, "error": "ليس لديك بريد وهمي، استخدم /gen أولاً"}), 404
    messages = get_temp_messages(email)
    if messages:
        formatted = []
        for msg in messages:
            formatted.append({
                "subject": msg.get('subject', 'بدون موضوع'),
                "body": msg.get('body_text', ''),
                "from": msg.get('from', 'غير معروف'),
                "date": msg.get('date', '')
            })
        return jsonify({"success": True, "messages": formatted})
    else:
        return jsonify({"success": True, "messages": [], "message": "لا توجد رسائل جديدة"})

@app.route('/delete', methods=['POST'])
def delete_account():
    data = request.get_json()
    user_id = data.get('user_id') or data.get('subscriber_id')
    if not user_id:
        return jsonify({"error": "missing user_id"}), 400
    if delete_user_data(user_id):
        return jsonify({"success": True, "message": "تم حذف بريدك"})
    else:
        return jsonify({"success": False, "error": "ليس لديك حساب"}), 404

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "API يعمل", "endpoints": ["/gen", "/get", "/delete"]})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
