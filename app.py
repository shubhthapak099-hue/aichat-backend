from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

@app.route("/suggest", methods=["POST"])
def suggest():
    try:
        data = request.json
        text = data.get("text", "")
        tone = data.get("tone", "")

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {
                        "role": "user",
                        "content": f"{tone}\n\nIMPORTANT: Rewrite ONLY this exact message. Do not change topic:\n\"{text}\"\n\nRules:\n- ONE version only\n- No explanation\n- No quotes\n- Keep same meaning and topic\n- Start with capital letter\n- End with punctuation"
                    }
                ],
                "max_tokens": 200
            }
        )

        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        return jsonify({"suggestion": answer.strip()})

    except Exception as e:
        return jsonify({"suggestion": "", "error": str(e)}), 500


@app.route("/alternatives", methods=["POST"])
def alternatives():
    try:
        data = request.json
        word = data.get("word", "")

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {
                        "role": "user",
                        "content": f"Give EXACTLY 3 single word alternatives separated by | only. No explanation. No numbers. Just 3 words. Example: happy = joyful|ecstatic|delighted. Word: {word}"
                    }
                ],
                "max_tokens": 20
            }
        )

        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        return jsonify({"alternatives": answer.strip()})

    except Exception as e:
        return jsonify({"alternatives": "", "error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
