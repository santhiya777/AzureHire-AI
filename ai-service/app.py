
from flask import Flask, jsonify, request
from flask_cors import CORS
from pypdf import PdfReader
import io
import json
import requests

app = Flask(__name__)
CORS(app)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "azurehire-ai-service",
        "model": MODEL
    })


# AI Assistant
@app.post("/ask")
def ask():
    body = request.get_json(silent=True) or {}
    question = (body.get("question") or "").strip()

    if not question:
        return jsonify({"error": "question is required"}), 400

    prompt = (
        "You are AzureHire AI, an assistant for recruitment support. "
        "Be factual, explain uncertainty, and never invent candidate qualifications.\n\n"
        f"Question: {question}"
    )

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 300,
                    "temperature": 0.1
                },
                "keep_alive": "5m"
            },
            timeout=180
        )

        response.raise_for_status()
        data = response.json()

        return jsonify({
            "answer": data.get("response", "").strip(),
            "model": MODEL
        })

    except requests.RequestException as exc:
        print("OLLAMA ASK ERROR:", repr(exc), flush=True)

        return jsonify({
            "error": "Could not reach Ollama. Make sure Ollama is running.",
            "details": str(exc)
        }), 502


# Resume PDF Extraction
@app.post("/parse-resume")
def parse_resume():
    if "file" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    file = request.files["file"]

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported"}), 400

    try:
        pdf = PdfReader(io.BytesIO(file.read()))

        text = "\n".join(
            page.extract_text() or "" for page in pdf.pages
        ).strip()

        if not text:
            return jsonify({
                "error": "No readable text found in PDF"
            }), 400

        return jsonify({
            "filename": file.filename,
            "pages": len(pdf.pages),
            "extracted_text": text
        })

    except Exception as exc:
        return jsonify({
            "error": "Could not read the PDF",
            "details": str(exc)
        }), 400


# AI Resume Analysis
@app.post("/analyze-resume")
def analyze_resume():
    body = request.get_json(silent=True) or {}
    resume_text = (body.get("resume_text") or "").strip()

    if not resume_text:
        return jsonify({
            "error": "resume_text is required"
        }), 400

    # Limit input size to reduce processing time
    resume_text = resume_text[:6000]

    prompt = f"""
You are AzureHire AI, a resume information extraction assistant.

Extract information from the resume below.

Return ONLY valid JSON with this exact structure:

{{
    "name": "",
    "email": "",
    "experience_years": "",
    "skills": [],
    "education": [
        {{
            "degree": "",
            "institution": "",
            "cgpa": ""
        }}
    ],
    "projects": [
        {{
            "name": "",
            "description": ""
        }}
    ],
    "work_experience": [
        {{
            "company": "",
            "position": "",
            "duration": ""
        }}
    ],
    "summary": ""
}}

Rules:
1. Use only facts explicitly mentioned in the resume.
2. Never invent experience, skills or qualifications.
3. Use "Not specified" for missing information.
4. Maximum 10 skills.
5. Maximum 2 education entries.
6. Maximum 3 projects.
7. Maximum 2 work experience entries.
8. Keep project descriptions short.
9. Summary must be maximum 2 sentences.
10. Do not include lengthy explanations.
11. Ensure all JSON strings and arrays are properly closed.

RESUME:
{resume_text}
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "num_predict": 1200,
                    "num_ctx": 4096,
                    "temperature": 0
                },
                "keep_alive": "5m"
            },
            timeout=300
        )

        response.raise_for_status()
        data = response.json()

        raw_output = data.get("response", "").strip()

        # Check whether Ollama completed generation
        if not data.get("done", False):
            print("OLLAMA GENERATION INCOMPLETE", flush=True)

            return jsonify({
                "error": "AI generation was incomplete. Please retry."
            }), 502

        analysis = json.loads(raw_output)

        return jsonify({
            "analysis": analysis,
            "model": MODEL
        })

    except requests.Timeout:
        print("OLLAMA ANALYSIS TIMED OUT", flush=True)

        return jsonify({
            "error": "AI analysis took too long. Please try again."
        }), 504

    except requests.RequestException as exc:
        print("OLLAMA REQUEST FAILED:", repr(exc), flush=True)

        return jsonify({
            "error": "Could not connect to Ollama",
            "details": str(exc)
        }), 502

    except json.JSONDecodeError as exc:
        print("AI JSON ERROR:", repr(exc), flush=True)
        print(
            "AI RAW OUTPUT:",
            raw_output[-1000:] if "raw_output" in locals() else "Unavailable",
            flush=True
        )

        return jsonify({
            "error": "AI returned incomplete or invalid JSON. Please retry."
        }), 502


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True
    )
