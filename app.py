
import os
import logging
import requests

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)

# Секретный ключ хранится только в Render Environment
VAAYA_API_KEY = os.environ.get("VAAYA_API_KEY")

# Настройки модели
API_URL = "https://vaaya.ai/api/llm/v1/chat/completions"
MODEL = "deepseek/deepseek-v4.1-flash:free"

SYSTEM_PROMPT = """
Ты — Мира, интеллектуальный помощник.

Твои правила:
- Тебя зовут Мира.
- Общайся на русском языке, если пользователь не попросил другой язык.
- Отвечай естественно, понятно и по существу.
- Помогай с программированием, технологиями, обучением и повседневными задачами.
- Не выдумывай факты.
- Если не знаешь ответа, честно сообщи об этом.
- Учитывай предыдущие сообщения в разговоре.
- Не повторяй вопрос пользователя без необходимости.
"""


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "name": "Mira AI",
        "status": "online",
        "provider": "Vaaya",
        "model": MODEL
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/chat", methods=["POST"])
def chat():
    if not VAAYA_API_KEY:
        return jsonify({
            "error": "VAAYA_API_KEY is missing in Render Environment"
        }), 500

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    messages = data.get("messages")

    if not isinstance(messages, list) or not messages:
        return jsonify({
            "error": "Messages must be a non-empty array"
        }), 400

    if len(messages) > 50:
        return jsonify({"error": "Too many messages"}), 400

    prepared_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    for message in messages:
        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str):
            continue

        if len(content) > 12000:
            return jsonify({
                "error": "Message is too long"
            }), 400

        prepared_messages.append({
            "role": role,
            "content": content
        })

    if len(prepared_messages) < 2:
        return jsonify({"error": "No valid messages"}), 400

    payload = {
        "model": MODEL,
        "messages": prepared_messages,
        "temperature": 0.7,
        "max_tokens": 2048
    }

    headers = {
        "Authorization": f"Bearer {VAAYA_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=(15, 180)
        )

        if not response.ok:
            logging.error(
                "Vaaya API error: HTTP %s: %s",
                response.status_code,
                response.text[:2000]
            )

            return jsonify({
                "error": "Vaaya API error",
                "details": response.text[:2000],
                "status": response.status_code
            }), 502

        try:
            result = response.json()
        except ValueError:
            logging.error(
                "Vaaya returned invalid JSON: %s",
                response.text[:1000]
            )

            return jsonify({
                "error": "Vaaya returned invalid JSON"
            }), 502

        choices = result.get("choices", [])

        if not choices:
            return jsonify({
                "error": "Model returned no choices",
                "details": str(result)[:1000]
            }), 502

        answer = choices[0].get("message", {}).get("content")

        if isinstance(answer, list):
            answer = "".join(
                part.get("text", "")
                for part in answer
                if isinstance(part, dict)
            )

        if not isinstance(answer, str) or not answer.strip():
            return jsonify({
                "error": "Model returned an empty answer"
            }), 502

        return jsonify({
            "answer": answer,
            "model": MODEL,
            "provider": "Vaaya"
        })

    except requests.exceptions.Timeout:
        logging.exception("Vaaya request timed out")

        return jsonify({
            "error": "Vaaya request timed out"
        }), 504

    except requests.exceptions.RequestException:
        logging.exception("Vaaya connection failed")

        return jsonify({
            "error": "Could not connect to Vaaya"
        }), 502

    except Exception:
        logging.exception("Unexpected server error")

        return jsonify({
            "error": "Internal server error"
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
