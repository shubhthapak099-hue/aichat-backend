from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

def call_groq(prompt, max_tokens=200):
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "llama-3.1-8b-instant",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens
        }
    )
    return response.json()["choices"][0]["message"]["content"].strip()

@app.route("/enhance", methods=["POST"])
def enhance():
    try:
        text = request.json.get("text", "")
        prompt = f"""You are an expert English word enhancer.
Your job is to improve the words and phrases in this text
to make it sound more impressive and polished.

STRICT RULES:
- Keep the exact same meaning
- Keep the exact same tone
- Replace weak or common words with stronger vocabulary
- Replace cliché phrases with fresher expressions
- If a phrase like "I am hearing you" exists change to "I am all ears"
- Keep the same length roughly
- If text is already good only improve minimally
- NEVER make it sound unnatural or forced
- Output ONLY the enhanced text nothing else
- Do not add any explanation

Text to enhance: {text}"""
        enhanced = call_groq(prompt, 200)
        return jsonify({"enhanced": enhanced})
    except Exception as e:
        return jsonify({"enhanced": "", "error": str(e)}), 500

@app.route("/suggest", methods=["POST"])
def suggest():
    try:
        text = request.json.get("text", "")
        tone = request.json.get("tone", "")
        prompt = f"""{tone}
IMPORTANT: Rewrite ONLY this exact message. Keep same topic:
"{text}"
Rules: ONE version. No explanation. No quotes. Keep meaning."""
        result = call_groq(prompt, 200)
        return jsonify({"suggestion": result})
    except Exception as e:
        return jsonify({"suggestion": "", "error": str(e)}), 500

@app.route("/alternatives", methods=["POST"])
def alternatives():
    try:
        word = request.json.get("word", "")
        prompt = f"""Give EXACTLY 3 single word alternatives
separated by | only. No explanation. No numbers.
Example: happy = joyful|ecstatic|delighted
Word: {word}"""
        result = call_groq(prompt, 20)
        return jsonify({"alternatives": result})
    except Exception as e:
        return jsonify({"alternatives": "", "error": str(e)}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
