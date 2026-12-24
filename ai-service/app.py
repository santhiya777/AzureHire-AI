
import os
import io
import json
import requests

from flask import Flask, jsonify, request
from flask_cors import CORS
from pypdf import PdfReader
from google import genai
from google.genai import types


app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Configuration
PORT = int(os.environ.get("PORT", 5001))

OLLAMA_URL = os.environ.get(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)

OLLAMA_MODEL = os.environ.get(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

GEMINI_MODEL = os.environ.get(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)

# Initialize Gemini only when an API key is available
gemini_client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY
    else None
)


def get_provider():
    return "gemini" if gemini_client else "ollama"


def generate_ai(prompt, json_mode=False, max_tokens=1200):

    # Cloud AI: Gemini
    if gemini_client:

        config = {
            "temperature": 0 if json_mode else 0.2,
            "max_output_tokens": max_tokens
        }

        if json_mode:
            config["response_mime_type"] = "application/json"

        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(**config)
        )

        output = (response.text or "").strip()

        if not output:
            raise RuntimeError("Gemini returned an empty response.")

        return output, GEMINI_MODEL

    # Local AI: Ollama
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": max_tokens,
            "num_ctx": 4096,
            "temperature": 0 if json_mode else 0.2
        },
        "keep_alive": "5m"
    }

    if json_mode:
        payload["format"] = "json"

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=300
    )

    response.raise_for_status()

    output = response.json().get("response", "").strip()

    if not output:
        raise RuntimeError("Ollama returned an empty response.")

    return output, OLLAMA_MODEL


# Health check
@app.get("/health")
def health():

    return jsonify({
        "status": "ok",
        "service": "azurehire-ai-service",
        "provider": get_provider(),
        "model": GEMINI_MODEL if gemini_client else OLLAMA_MODEL
    })


# AI Assistant
@app.post("/ask")
def ask():

    body = request.get_json(silent=True) or {}
    question = (body.get("question") or "").strip()

    if not question:
        return jsonify({
            "error": "Question is required."
        }), 400

    prompt = f"""
You are AzureHire AI, an assistant for recruitment support.

Your responsibilities:
- Answer recruitment and HR technology questions.
- Explain skills required for job roles.
- Help recruiters understand candidate profiles.
- Provide factual and practical suggestions.
- Never invent candidate qualifications or experience.
- Clearly explain uncertainty.

Question:
{question}
"""

    try:

        answer, model = generate_ai(
            prompt,
            json_mode=False,
            max_tokens=500
        )

        return jsonify({
            "answer": answer,
            "model": model,
            "provider": get_provider()
        })

    except Exception:
        app.logger.exception("AI assistant request failed")

        return jsonify({
            "error": "AI assistant is temporarily unavailable."
        }), 502


# Resume PDF Extraction
@app.post("/parse-resume")
def parse_resume():

    if "file" not in request.files:
        return jsonify({
            "error": "No resume file uploaded."
        }), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({
            "error": "Invalid filename."
        }), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({
            "error": "Only PDF files are supported."
        }), 400

    try:

        pdf = PdfReader(io.BytesIO(file.read()))

        extracted_text = "\n".join(
            page.extract_text() or ""
            for page in pdf.pages
        ).strip()

        if not extracted_text:
            return jsonify({
                "error": "No readable text found in the PDF."
            }), 400

        return jsonify({
            "filename": file.filename,
            "pages": len(pdf.pages),
            "extracted_text": extracted_text
        })

    except Exception:
        app.logger.exception("Resume PDF extraction failed")

        return jsonify({
            "error": "Could not read the uploaded PDF."
        }), 400


# AI Resume Analysis
@app.post("/analyze-resume")
def analyze_resume():

    body = request.get_json(silent=True) or {}

    resume_text = (body.get("resume_text") or "").strip()

    if not resume_text:
        return jsonify({
            "error": "Resume text is required."
        }), 400

    # Limit resume content
    resume_text = resume_text[:6000]

    prompt = f"""
You are AzureHire AI, a resume information extraction assistant.

Extract information from the resume below.

Return ONLY valid JSON using this exact structure:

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
10. Return valid JSON only.

Important:
Do not calculate years of experience from project duration.
Do not treat internships or projects as full-time employment.

RESUME:
{resume_text}
"""

    try:

        raw_output, model = generate_ai(
            prompt,
            json_mode=True,
            max_tokens=1500
        )

        analysis = json.loads(raw_output)

        return jsonify({
            "analysis": analysis,
            "model": model,
            "provider": get_provider()
        })

    except json.JSONDecodeError:
        app.logger.exception("Invalid JSON returned by AI")

        return jsonify({
            "error": "AI returned invalid JSON. Please retry."
        }), 502

    except Exception:
        app.logger.exception("Resume AI analysis failed")

        return jsonify({
            "error": "AI resume analysis is temporarily unavailable."
        }), 502


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=PORT,
        debug=False
    )
