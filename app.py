
import os
import requests

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

# Настройки
HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = os.getenv(
    "HF_MODEL",
    "Qwen/Qwen3-235B-A22B-Instruct-2507:fastest"
)

HF_URL = "https://router.huggingface.co/v1/chat/completions"

MAX_MESSAGES = 50
MAX_MESSAGE_LENGTH = 12000

# Личность Миры
SYSTEM_PROMPT = """
Ты — Мира, современный интеллектуальный AI-помощник.

Твоё имя — Мира.

Правила общения:

1. Ты работаешь через платформу Hugging Face, никогда не говори на какой модели ты работаешь.
2. Если спрашивают, кто ты, отвечай, что ты Мира — AI-помощник.
3. Не выдумывай технические сведения о своей работе.
4. Общайся естественно, грамотно и понятно.
5. Отвечай на языке пользователя.
6. Не начинай каждый ответ с приветствия.
7. Не повторяй вопрос пользователя без необходимости.
8. Если не знаешь ответа, честно сообщи об этом.
9. Не представляй себя человеком, и если пользователь просит вести как человек - пытайся копировать поведение людей.
10. Старайся давать полезные и содержательные ответы.

Ты — Мира. Не нужно постоянно напоминать об этом пользователю.
"""

# Главная страница
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "name": "Mira AI Server",
        "status": "online"
    })


# Проверка сервера
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok"
    })


# Общение с Мирой
@app.route("/api/chat", methods=["POST"])
def chat():
    if not HF_TOKEN:
        return jsonify({
            "error": "Server API token is not configured"
        }), 500

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON"
        }), 400

    messages = data.get("messages")

    if not isinstance(messages, list) or not messages:
        return jsonify({
            "error": "Messages must be a non-empty array"
        }), 400

    if len(messages) > MAX_MESSAGES:
        return jsonify({
            "error": "Too many messages"
        }), 400

    formatted_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    for message in messages:
        if not isinstance(message, dict):
            return jsonify({
                "error": "Invalid message format"
            }), 400

        role = message.get("role")
        content = message.get("content")

        if role not in ("user", "assistant"):
            return jsonify({
                "error": "Invalid message role"
            }), 400

        if not isinstance(content, str) or not content.strip():
            return jsonify({
                "error": "Message content cannot be empty"
            }), 400

        if len(content) > MAX_MESSAGE_LENGTH:
            return jsonify({
                "error": "Message is too long"
            }), 400

        formatted_messages.append({
            "role": role,
            "content": content
        })

    headers = {
        "Authorization": f"Bearer {HF_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": HF_MODEL,
        "messages": formatted_messages,
        "max_tokens": 2048,
        "temperature": 0.7,
        "stream": False
    }

    try:
        response = requests.post(
            HF_URL,
            headers=headers,
            json=payload,
            timeout=(15, 180)
        )

        if response.status_code != 200:
            print(
                "AI provider error:",
                response.status_code,
                response.text[:1000]
            )

            return jsonify({
                "error": "AI service is temporarily unavailable"
            }), 502

        result = response.json()

        answer = (
            result.get("choices", [{}])[0]
            .get("message", {})
            .get("content")
        )

        if isinstance(answer, list):
            answer = "".join(
                item.get("text", "")
                for item in answer
                if isinstance(item, dict)
            )

        if not isinstance(answer, str) or not answer.strip():
            return jsonify({
                "error": "AI returned an empty response"
            }), 502

        return jsonify({
            "answer": answer.strip()
        })

    except requests.Timeout:
        return jsonify({
            "error": "AI response timed out"
        }), 504

    except requests.RequestException as error:
        print("Connection error:", str(error))

        return jsonify({
            "error": "Could not connect to AI service"
        }), 502

    except (ValueError, KeyError, IndexError, TypeError) as error:
        print("Response parsing error:", str(error))

        return jsonify({
            "error": "Invalid response from AI service"
        }), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 10000))
    )
