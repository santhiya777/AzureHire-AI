
import os
import io
import time
import json
import logging
import requests

from flask import Flask, jsonify, request
from flask_cors import CORS
from pypdf import PdfReader
from google import genai
from google.genai import types


# ==========================================================
# APPLICATION CONFIGURATION
# ==========================================================

app = Flask(__name__)

CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

logging.basicConfig(level=logging.INFO)

PORT = int(os.environ.get("PORT", 5001))


# ==========================================================
# OLLAMA CONFIGURATION - LOCAL DEVELOPMENT
# ==========================================================

OLLAMA_URL = os.environ.get(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)

OLLAMA_MODEL = os.environ.get(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)


# ==========================================================
# GEMINI CONFIGURATION - CLOUD DEPLOYMENT
# ==========================================================

GEMINI_API_KEY = os.environ.get(
    "GEMINI_API_KEY", ""
).strip()

GEMINI_MODEL = os.environ.get(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)

gemini_client = None

if GEMINI_API_KEY:
    try:
        gemini_client = genai.Client(
            api_key=GEMINI_API_KEY
        )
        app.logger.info(
            "Gemini client initialized successfully."
        )
    except Exception:
        app.logger.exception(
            "Gemini client initialization failed."
        )


# ==========================================================
# AI PROVIDER
# ==========================================================

def get_provider():

    if gemini_client is not None:
        return "gemini"

    return "ollama"


def get_model():

    if gemini_client is not None:
        return GEMINI_MODEL

    return OLLAMA_MODEL


# ==========================================================
# GEMINI / OLLAMA AI GENERATION
# ==========================================================


def generate_ai(prompt, json_mode=False, max_tokens=1200):

    gemini_errors = []
    fallback_model = os.environ.get(
        "GEMINI_FALLBACK_MODEL",
        "gemini-3.5-flash-lite"
    )

    # ------------------------------------------------------
    # GEMINI PRIMARY + SECONDARY MODEL
    # ------------------------------------------------------

    if gemini_client is not None:

        models_to_try = [
            (GEMINI_MODEL, 4),
            (fallback_model, 2)
        ]

        for model_name, max_attempts in models_to_try:

            if model_name == GEMINI_MODEL and not model_name:
                continue

            if model_name == fallback_model and model_name == GEMINI_MODEL:
                continue

            config = {
                "max_output_tokens": max_tokens
            }

            if model_name.startswith("gemini-3"):
                config["thinking_config"] = types.ThinkingConfig(
                    thinking_level=types.ThinkingLevel.LOW
                )
            else:
                config["temperature"] = 0 if json_mode else 0.2

            if json_mode:
                config["response_mime_type"] = "application/json"

            retry_delays = [2, 4, 8]

            for attempt in range(max_attempts):

                try:
                    app.logger.info(
                        "Trying Gemini model %s, attempt %s/%s.",
                        model_name,
                        attempt + 1,
                        max_attempts
                    )

                    response = gemini_client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=types.GenerateContentConfig(**config)
                    )

                    output = (response.text or "").strip()

                    if not output:
                        raise RuntimeError(
                            f"{model_name} returned an empty response."
                        )

                    app.logger.info(
                        "Gemini response successful using %s.",
                        model_name
                    )

                    return output, model_name

                except Exception as exc:

                    gemini_errors.append(
                        f"{model_name}: {exc}"
                    )

                    status_code = (
                        getattr(exc, "code", None)
                        or getattr(exc, "status_code", None)
                    )

                    try:
                        status_code = int(status_code)
                    except (TypeError, ValueError):
                        status_code = None

                    app.logger.warning(
                        "%s failed with status %s: %s",
                        model_name,
                        status_code,
                        exc
                    )

                    if status_code in (429, 500, 502, 503, 504):

                        if attempt < max_attempts - 1:
                            delay = retry_delays[attempt]

                            app.logger.info(
                                "Retrying %s in %s seconds.",
                                model_name,
                                delay
                            )

                            time.sleep(delay)
                            continue

                    break

    # ------------------------------------------------------
    # LOCAL OLLAMA FALLBACK
    # Do not call laptop-local Ollama from Render.
    # ------------------------------------------------------

    is_render = bool(
        os.environ.get("RENDER_SERVICE_ID")
        or os.environ.get("RENDER")
    )

    if not is_render:

        app.logger.warning("Trying local Ollama fallback.")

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

        try:
            response = requests.post(
                OLLAMA_URL,
                json=payload,
                timeout=(3, 300)
            )

            response.raise_for_status()

            output = (
                response.json().get("response", "")
            ).strip()

            if not output:
                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            app.logger.info("Ollama response successful.")

            return output, OLLAMA_MODEL

        except Exception as ollama_error:

            app.logger.exception("Ollama fallback failed.")

            raise RuntimeError(
                "Gemini models and local Ollama are unavailable. "
                f"Gemini errors: {gemini_errors}. "
                f"Ollama error: {ollama_error}"
            ) from ollama_error

    raise RuntimeError(
        "Both Gemini models are unavailable. "
        f"Errors: {gemini_errors}"
    )


# ==========================================================
# NORMALIZE AI RESUME RESPONSE
# ==========================================================

def normalize_analysis(data):

    if not isinstance(data, dict):

        raise ValueError(
            "AI returned an invalid candidate object."
        )

    def text_value(value):

        if value is None or value == "":
            return "Not specified"

        return str(value)

    skills = data.get("skills", [])

    if isinstance(skills, str):

        skills = [
            item.strip()
            for item in skills.split(",")
            if item.strip()
        ]

    if not isinstance(skills, list):
        skills = []

    education = data.get("education", [])

    if not isinstance(education, list):
        education = []

    projects = data.get("projects", [])

    if not isinstance(projects, list):
        projects = []

    work_experience = data.get("work_experience", [])

    if not isinstance(work_experience, list):
        work_experience = []

    return {
        "name": text_value(data.get("name")),
        "email": text_value(data.get("email")),
        "experience_years": text_value(
            data.get("experience_years")
        ),
        "skills": [
            str(skill)
            for skill in skills[:10]
        ],
        "education": [
            {
                "degree": text_value(
                    item.get("degree")
                ),
                "institution": text_value(
                    item.get("institution")
                ),
                "cgpa": text_value(
                    item.get("cgpa")
                )
            }
            for item in education[:2]
            if isinstance(item, dict)
        ],
        "projects": [
            {
                "name": text_value(
                    item.get("name")
                ),
                "description": text_value(
                    item.get("description")
                )
            }
            for item in projects[:3]
            if isinstance(item, dict)
        ],
        "work_experience": [
            {
                "company": text_value(
                    item.get("company")
                ),
                "position": text_value(
                    item.get("position")
                ),
                "duration": text_value(
                    item.get("duration")
                )
            }
            for item in work_experience[:2]
            if isinstance(item, dict)
        ],
        "summary": text_value(
            data.get("summary")
        )
    }


# ==========================================================
# HEALTH CHECK
# ==========================================================

@app.get("/health")
def health():

    return jsonify({
        "status": "ok",
        "service": "azurehire-ai-service",
        "provider": get_provider(),
        "model": get_model()
    })


# ==========================================================
# AI RECRUITMENT ASSISTANT
# ==========================================================

@app.post("/ask")
def ask():

    body = request.get_json(silent=True) or {}

    question = body.get("question", "")

    if not isinstance(question, str):
        return jsonify({
            "error": "Question must be text."
        }), 400

    question = question.strip()

    if not question:

        return jsonify({
            "error": "Question is required."
        }), 400

    prompt = f"""
You are AzureHire AI, an intelligent recruitment
and HR technology assistant.

Your responsibilities:

1. Answer recruitment-related questions.
2. Explain technical skills required for job roles.
3. Help recruiters understand candidate profiles.
4. Provide practical hiring suggestions.
5. Explain AI, machine learning and software roles.
6. Never invent candidate qualifications.
7. Clearly communicate uncertainty.

Give clear, useful and professional answers.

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

        app.logger.exception(
            "AI assistant request failed."
        )

        return jsonify({
            "error": "AI assistant is temporarily unavailable."
        }), 502


# ==========================================================
# RESUME PDF EXTRACTION
# ==========================================================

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

        pdf_bytes = file.read()

        if not pdf_bytes:

            return jsonify({
                "error": "Uploaded PDF is empty."
            }), 400

        pdf = PdfReader(
            io.BytesIO(pdf_bytes)
        )

        if pdf.is_encrypted:

            return jsonify({
                "error": "Password-protected PDFs are not supported."
            }), 400

        extracted_text = "\n".join(
            page.extract_text() or ""
            for page in pdf.pages
        ).strip()

        if not extracted_text:

            return jsonify({
                "error": (
                    "No readable text found in the PDF. "
                    "Scanned PDFs may require OCR."
                )
            }), 400

        return jsonify({
            "filename": file.filename,
            "pages": len(pdf.pages),
            "extracted_text": extracted_text
        })

    except Exception:

        app.logger.exception(
            "Resume PDF extraction failed."
        )

        return jsonify({
            "error": "Could not read the uploaded PDF."
        }), 400


# ==========================================================
# AI RESUME ANALYSIS
# ==========================================================

@app.post("/analyze-resume")
def analyze_resume():

    body = request.get_json(silent=True) or {}

    resume_text = body.get("resume_text", "")

    if not isinstance(resume_text, str):

        return jsonify({
            "error": "Resume text must be a string."
        }), 400

    resume_text = resume_text.strip()

    if not resume_text:

        return jsonify({
            "error": "Resume text is required."
        }), 400

    # Limit input to keep processing manageable.
    resume_text = resume_text[:6000]

    prompt = f"""
You are AzureHire AI, a professional resume
information extraction assistant.

Read the resume carefully and extract candidate
information.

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

STRICT RULES:

1. Use only information explicitly stated in the resume.
2. Never invent qualifications or experience.
3. Use "Not specified" for missing text fields.
4. Return no more than 10 skills.
5. Return no more than 2 education entries.
6. Return no more than 3 projects.
7. Return no more than 2 work experience entries.
8. Keep project descriptions concise.
9. Summary must contain at most 2 sentences.
10. Return valid JSON only.
11. Do not treat academic projects as employment.
12. Do not treat internships as full-time employment.
13. Do not invent CGPA or years of experience.
14. Preserve the actual candidate information.

RESUME CONTENT:

{resume_text}
"""

    try:

        app.logger.info(
            "Starting resume analysis using %s.",
            get_provider()
        )

        raw_output, model = generate_ai(
            prompt,
            json_mode=True,
            max_tokens=1200
        )

        analysis = json.loads(raw_output)

        analysis = normalize_analysis(analysis)

        app.logger.info(
            "Resume analysis completed successfully."
        )

        return jsonify({
            "analysis": analysis,
            "model": model,
            "provider": get_provider()
        })

    except json.JSONDecodeError:

        app.logger.exception(
            "AI returned invalid JSON."
        )

        return jsonify({
            "error": (
                "AI returned invalid JSON. "
                "Please try again."
            )
        }), 502

    except Exception:

        app.logger.exception(
            "Resume AI analysis failed."
        )

        return jsonify({
            "error": (
                "AI resume analysis is temporarily unavailable."
            )
        }), 502


# ==========================================================
# APPLICATION ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=PORT,
        debug=False
    )
