import os
import sqlite3
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables (local) or Render env
load_dotenv()

app = Flask(__name__)

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Generation config (you can tweak this)
generation_config = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 8192,
}

# Updated model to Gemini 2.0 Flash (stable, fast, and supported as of Nov 2025)
model = genai.GenerativeModel("gemini-2.0-flash", generation_config=generation_config)

# Database setup
DB_NAME = "queries.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS queries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT,
                        user_question TEXT,
                        ai_response TEXT
                    )''')
        conn.commit()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    user_question = request.json.get("question", "").strip()
    
    if not user_question:
        return jsonify({"error": "No question provided"}), 400

    try:
        # Call Gemini API
        response = model.generate_content(user_question)
        ai_answer = response.text

        # Save to database
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(DB_NAME) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO queries (timestamp, user_question, ai_response) VALUES (?, ?, ?)",
                      (timestamp, user_question, ai_answer))
            conn.commit()

        return jsonify({"answer": ai_answer})

    except Exception as e:
        return jsonify({"error": f"API Error: {str(e)} (Check console for available models)"}), 500

if __name__ == "__main__":
    # Print available models to console for debugging
    print("Available Gemini models:")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f" - {m.name} (supports generateContent)")
    
    init_db()
    app.run(debug=True)