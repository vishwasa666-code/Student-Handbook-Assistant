
import os, json, re
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from pypdf import PdfReader
from openai import OpenAI

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
DATA_FILE = Path("Data/dsa_questions.json")
HANDBOOK_TEXT = ""

def load_dsa():
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def extract_pdf(path):
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def chunks(text, size=900, overlap=120):
    text = re.sub(r"\s+", " ", text).strip()
    result, start = [], 0
    while start < len(text):
        result.append(text[start:start+size])
        start += size-overlap
    return result

def retrieve(query, text, limit=4):
    parts = chunks(text)
    terms = [t.lower() for t in re.findall(r"\w+", query) if len(t) > 2]
    scored = []
    for part in parts:
        low = part.lower()
        score = sum(low.count(term) for term in terms)
        if score:
            scored.append((score, part))
    scored.sort(reverse=True)
    return [p for _, p in scored[:limit]]

def answer_question(question):
    global HANDBOOK_TEXT
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    handbook_matches = retrieve(question, HANDBOOK_TEXT) if HANDBOOK_TEXT else []
    dsa = load_dsa()
    qlow = question.lower()
    dsa_matches = [item for item in dsa if any(w in (item.get("question","")+" "+item.get("answer","")).lower() for w in re.findall(r"\w+", qlow) if len(w)>3)][:3]
    context = "\n\n".join(handbook_matches)
    if dsa_matches:
        context += "\n\nDSA reference:\n" + "\n".join(f"Q: {x['question']}\nA: {x['answer']}" for x in dsa_matches)
    if api_key:
        try:
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[
                    {"role":"system","content":"You are a helpful Student Handbook Assistant. Answer in simple, clear language. Prioritize the supplied handbook and DSA reference. If the provided material does not contain the answer, say so and give general guidance separately."},
                    {"role":"user","content":f"Question: {question}\n\nRelevant material:\n{context or 'No matching handbook text or DSA entry was found.'}"}
                ],
                temperature=0.2
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"AI service error: {e}. Check your API key and internet connection."
    if dsa_matches:
        return "\n\n".join(f"**{x['question']}**\n{x['answer']}" for x in dsa_matches)
    if handbook_matches:
        return "I found these relevant sections in your uploaded handbook:\n\n" + "\n\n---\n\n".join(handbook_matches)
    return "I couldn't find a matching answer. Upload your student handbook PDF, or add an OpenAI API key in the .env file for AI-powered answers."

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"answer":"Please type a question first."}), 400
    return jsonify({"answer": answer_question(question)})

@app.route("/upload", methods=["POST"])
def upload():
    global HANDBOOK_TEXT
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(".pdf"):
        return jsonify({"message":"Please select a PDF file."}), 400
    safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", file.filename)
    path = UPLOAD_DIR / safe_name
    file.save(path)
    try:
        HANDBOOK_TEXT = extract_pdf(path)
        return jsonify({"message":f"Uploaded {safe_name}. Extracted {len(HANDBOOK_TEXT)} characters."})
    except Exception as e:
        return jsonify({"message":f"Could not read this PDF: {e}"}), 400

@app.route("/health")
def health():
    return jsonify({"status":"ok", "handbook_loaded":bool(HANDBOOK_TEXT)})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080, debug=True)
