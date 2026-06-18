from flask import Flask, request, jsonify
import requests
import os
import json

app = Flask(__name__)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")


def call_groq(prompt, max_tokens=200, temperature=0.5):
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "llama-3.1-8b-instant",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature
        },
        timeout=15
    )
    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


@app.route("/enhance", methods=["POST"])
def enhance():
    try:
        text = request.json.get("text", "").strip()
        if len(text) < 3:
            return jsonify({"replacements": []})

        prompt = f"""Find 1 to 4 individual words or very short phrases (max 3 words) in this text that have a more impressive or polished alternative, WITHOUT changing meaning or tone.

STRICT RULES:
- "find" must be copied EXACTLY as it appears in the text below, same spelling and case
- "replace" must mean exactly the same thing, just sound stronger
- Do not change tone or meaning, do not add new ideas
- Skip names, numbers, slang you are unsure about
- Maximum 4 replacements
- If nothing genuinely needs improving, return an empty array
- Respond with ONLY valid JSON, no markdown, no explanation:
[{{"find": "exact text here", "replace": "better text here"}}]

Text: "{text}\""""

        raw = call_groq(prompt, max_tokens=250, temperature=0.3)

        cleaned = raw.replace("```json", "").replace("```", "").strip()
        start = cleaned.find("[")
        end = cleaned.rfind("]")

        replacements = []
        if start != -1 and end != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start:end + 1])
                for item in parsed:
                    find = str(item.get("find", "")).strip()
                    replace = str(item.get("replace", "")).strip()
                    if find and replace and find.lower() != replace.lower() and find in text:
                        replacements.append({"find": find, "replace": replace})
            except Exception:
                replacements = []

        return jsonify({"replacements": replacements[:4]})

    except Exception as e:
        return jsonify({"replacements": [], "error": str(e)}), 500


@app.route("/alternatives", methods=["POST"])
def alternatives():
    try:
        word = request.json.get("word", "").strip()
        if not word:
            return jsonify({"alternatives": ""})

        prompt = f"""Give exactly 3 single-word alternatives for the word "{word}".
The 3 words must be different from each other and from the original word.
Respond ONLY in this exact format, nothing else: word1|word2|word3"""

        result = call_groq(prompt, max_tokens=20, temperature=0.8)
        result = result.replace("\n", " ").strip()
        return jsonify({"alternatives": result})

    except Exception as e:
        return jsonify({"alternatives": "", "error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
