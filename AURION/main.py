from flask import Flask, request, jsonify, render_template
from groq import Groq
from dotenv import load_dotenv
import os
import json

# 🔹 Load API key dari file .env
load_dotenv()
app = Flask(__name__)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 📁 Lokasi file log chat
HISTORY_FILE = "logs/chat_history.json"
os.makedirs("logs", exist_ok=True)

# 📘 Fungsi bantu untuk baca/tulis riwayat
def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_message(role, message):
    history = load_history()
    history.append({"role": role, "message": message})
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=4)

def clear_history():
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False, indent=4)

# 🌐 ROUTE: Halaman utama
@app.route('/')
def home():
    history = load_history()
    return render_template("index.html", history=history)

# 🌐 ROUTE: Mengirim pertanyaan ke AURION
@app.route('/ask', methods=['POST'])
def ask_aurion():
    data = request.get_json(silent=True)
    if not data or "message" not in data:
        return jsonify({"error": "Pesan kosong"}), 400

    user_message = data["message"].strip()
    mode = data.get("mode", "default")

    save_message("user", user_message)

    system_prompt = {
        "default": "Kamu adalah AURION, asisten AI yang ramah dan logis.",
        "analisis": "Kamu adalah AURION, AI ahli analisis data dan statistik deskriptif.",
        "strategi": "Kamu adalah AURION, AI taktis yang membantu membuat strategi dan solusi efisien.",
        "debug": "Kamu adalah AURION, AI yang membantu memperbaiki kode dan menemukan error."
    }.get(mode, "Kamu adalah AURION, AI multifungsi yang efisien.")

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        )

        reply = completion.choices[0].message.content
        save_message("AURION", reply)
        return jsonify({"reply": reply})

    except Exception as e:
        error_msg = str(e)
        save_message("system", f"⚠️ Terjadi error: {error_msg}")
        return jsonify({"error": error_msg}), 500

# 🌐 ROUTE: Hapus riwayat
@app.route('/reset', methods=['POST'])
def reset_chat():
    clear_history()
    return jsonify({"status": "Riwayat chat berhasil dihapus."})

# 🚀 Jalankan AURION (Render compatible)
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 AURION v2.2 siap digunakan di http://0.0.0.0:{port}")
    app.run(host='0.0.0.0', port=port, debug=True)