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

        tone_instructions = {
            "Love": "You are texting your romantic partner. Be warm, sweet, and genuine. Keep it short (1-2 sentences max). No 'xoxo', no cheesy metaphors. Sound like a real person. Use lowercase casually.",
            "Family": "You are texting a parent or sibling. Be respectful, warm, and caring. Keep the original meaning. Short and natural. No slang. No emojis unless it fits naturally.",
            "Friends": "You are texting a close friend. Use casual, friendly language. Keep it very short (1 sentence preferred). Use 'u', 'r', 'lol' etc naturally. Add one emoji only if it fits. No cringe."
        }

        instruction = tone_instructions.get(tone, tone_instructions["Friends"])

        prompt = f"""{instruction}

IMPORTANT: Rewrite this exact message in a {tone} tone:
"{text}"

STRICT RULES:
- Keep the SAME meaning and topic
- Do NOT add new ideas, questions, or plans
- Respond with ONLY the rewritten message
- Maximum 2 short sentences
- No quotes, no explanation
- No "xoxo", no "sending love and hugs", no poetic language
- Sound like a real human chatting, not a greeting card"""

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 80,
                "temperature": 0.7
            }
        )

        result = response.json()
        answer = result["choices"][0]["message"]["content"].strip()
        answer = answer.replace("xoxo", "").replace("XOXO", "").strip()
        if not answer:
            answer = text
        return jsonify({"suggestion": answer})

    except Exception as e:
        return jsonify({"suggestion": "", "error": str(e)}), 500


@app.route("/alternatives", methods=["POST"])
def alternatives():
    try:
        data = request.json
        word = data.get("word", "")

        prompt = (
            f"Give exactly 5 single word alternatives for the word '{word}'. "
            f"They must be different from the most common synonyms. "
            f"Be creative and varied. "
            f"Respond ONLY with words separated by | symbol. "
            f"Example for 'happy': joyful|ecstatic|delighted|content|pleased "
            f"No numbers, no explanation, no extra text."
        )

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 30,
                "temperature": 0.9
            }
        )

        result = response.json()
        answer = result["choices"][0]["message"]["content"].strip()
        return jsonify({"alternatives": answer})

    except Exception as e:
        return jsonify({"alternatives": "", "error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
