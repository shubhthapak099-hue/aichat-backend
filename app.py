from flask import Flask, request, jsonify
import requests
import os
import json

app = Flask(__name__)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")


def call_groq(prompt, max_tokens=300, temperature=0.4):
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

        prompt = f"""You are an expert at upgrading plain phrases into more impressive, natural English while keeping the EXACT same meaning.

You must actively look for:
1. Common phrases that have a well-known stronger idiom (e.g. "I am hearing you" → "I am all ears", "I am very tired" → "I am exhausted", "that was good" → "that was excellent")
2. Weak/overused single words that have stronger synonyms (e.g. "good" → "great", "bad" → "terrible", "happy" → "thrilled")
3. Filler phrases that can be tightened (e.g. "kind of" → "somewhat", "a lot of" → "plenty of")

EXAMPLES:
Text: "I am hearing you on this"
Output: [{{"find": "I am hearing you", "replace": "I am all ears"}}]

Text: "that meeting was good and I am very tired now"
Output: [{{"find": "good", "replace": "productive"}}, {{"find": "very tired", "replace": "exhausted"}}]

Text: "okay see you tomorrow"
Output: []

RULES:
- "find" must be an EXACT substring copied from the text, same spelling and case
- Find 1 to 3 of the STRONGEST improvements available — do not skip an obvious one
- "replace" must mean exactly the same thing, just sound more impressive
- NEVER change meaning, NEVER add new information, NEVER change tone
- If text is already simple/short with nothing obvious to improve, return empty array
- "find" and "replace" must never be the same word
- Respond with ONLY a valid JSON array, nothing else, no markdown, no explanation

Text: "{text}\""""

        raw = call_groq(prompt, max_tokens=300, temperature=0.4)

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
                    if (
                        find and replace
                        and find.lower() != replace.lower()
                        and find in text
                        and len(find.split()) <= 5
                    ):
                        replacements.append({"find": find, "replace": replace})
            except Exception:
                replacements = []

        return jsonify({"replacements": replacements[:3]})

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
