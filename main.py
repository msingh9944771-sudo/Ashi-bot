import os
import requests
from flask import Flask, request
from google import genai
from google.genai import types

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
PAGE_ACCESS_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "ashi_secret_123")
ALLOWED_SENDER_ID = os.environ.get("ALLOWED_SENDER_ID", "")

client = genai.Client(api_key=GEMINI_API_KEY)

@app.route("/", methods=["GET"])
def home():
    return "Bot is running", 200

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        if request.args.get("hub.verify_token") == VERIFY_TOKEN:
            return request.args.get("hub.challenge"), 200
        return "Verification failed", 403

    data = request.get_json(silent=True) or {}
    try:
        for entry in data.get("entry", []):
            for messaging in entry.get("messaging", []):
                sender_id = messaging.get("sender", {}).get("id")
                message = messaging.get("message", {})
                text = message.get("text")

                if sender_id and text and sender_id == ALLOWED_SENDER_ID:
                    reply = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=text,
                        config=types.GenerateContentConfig(
                            system_instruction="Tum Ashi ho — calm, caring aur natural Hinglish mein baat karne wali. Replies short, warm aur real rakho."
                        ),
                    )
                    if reply.text:
                        send_instagram_reply(sender_id, reply.text)
    except Exception as e:
        print("Error:", e)

    return "ok", 200

def send_instagram_reply(recipient_id, text):
    url = f"https://graph.facebook.com/v21.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text},
    }
    requests.post(url, json=payload, timeout=15)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
