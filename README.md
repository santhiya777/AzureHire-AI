# AzureHire AI – Starter Project

A local-first starter for a multi-agent recruitment assistant, designed to simplify recruitment workflows using AI-powered resume processing and intelligent candidate evaluation.

## Architecture

AzureHire AI follows a modular architecture with three main application layers:

- **Frontend:** React + Vite
- **Backend:** Spring Boot REST API
- **AI Service:** Python Flask + Ollama

### Current Architecture

```mermaid
flowchart TB
    USER["Recruiter / User"]

    subgraph FRONTEND["Frontend Layer"]
        REACT["React + Vite UI"]
    end

    subgraph BACKEND["Backend Layer - Java"]
        SPRING["Spring Boot REST API"]
        HEALTH["Health API"]
        AIAPI["AI Assistant API"]
        RESUME["Resume Upload API"]
        CANDIDATES["Candidate API"]
    end

    subgraph AI["AI Processing Layer - Python"]
        FLASK["Python Flask Service"]
        PARSER["PDF Resume Parser"]
        EXTRACT["Resume Information Extraction"]
        ASSISTANT["AI Recruitment Assistant"]
    end

    subgraph LOCAL["Local AI Runtime"]
        OLLAMA["Ollama"]
        MODEL["Qwen 2.5 - 3B"]
    end

    USER --> REACT
    REACT --> SPRING

    SPRING --> HEALTH
    SPRING --> AIAPI
    SPRING --> RESUME
    SPRING --> CANDIDATES

    AIAPI --> FLASK
    RESUME --> FLASK

    FLASK --> PARSER
    PARSER --> EXTRACT
    FLASK --> ASSISTANT

    ASSISTANT --> OLLAMA
    OLLAMA --> MODEL

    MODEL --> ASSISTANT
    ASSISTANT --> FLASK
    FLASK --> SPRING
    SPRING --> REACT
```

### Planned Future Architecture

The following architecture represents the planned evolution towards an agent-based recruitment system.

```mermaid
flowchart LR
    DOCS["Resumes & Job Descriptions"]
    PARSE["Document Parsing"]
    MATCH["Evidence-Based Candidate Matching"]
    VECTOR["ChromaDB Vector Database"]
    AGENTS["Microsoft Agent Framework"]
    SEARCH["Azure AI Search / Foundry IQ"]
    OUTPUT["Ranked Candidates & Recruitment Insights"]

    DOCS --> PARSE
    PARSE --> MATCH
    PARSE --> VECTOR
    VECTOR --> AGENTS
    MATCH --> AGENTS
    SEARCH -. Optional Cloud Retrieval .-> AGENTS
    AGENTS --> OUTPUT
```

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Java, Spring Boot |
| AI Service | Python, Flask |
| Local LLM | Ollama, Qwen 2.5 3B |
| API Communication | REST APIs |
| Planned Database | MongoDB |
| Planned Vector Database | ChromaDB |
| Planned Agent Orchestration | Microsoft Agent Framework |
| Optional Cloud Integration | Azure AI Search / Foundry IQ |

## Prerequisites

Install the following tools before starting:

- Java 17 or 21
- Maven 3.9+
- Python 3.10+
- Node.js 20+
- Ollama

## 1. Start Ollama

Download Ollama:

https://ollama.com/download

Pull the Qwen model:

```powershell
ollama pull qwen2.5:3b
```

Start Ollama:

```powershell
ollama serve
```

If Ollama is already running as a Windows application, you do not need to run `ollama serve` again.

## 2. Start the Python AI Service

Open a terminal:

```powershell
cd ai-service
```

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the Flask service:

```powershell
python app.py
```

The AI service runs at:

`http://localhost:5001`

## 3. Start Spring Boot

Open a second terminal:

```powershell
cd backend
```

Run the backend:

```powershell
mvn spring-boot:run
```

The Spring Boot API runs at:

`http://localhost:8080`

### Test Backend Health

```powershell
curl http://localhost:8080/api/health
```

## 4. Start React Frontend

Open a third terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

Open the URL printed by Vite, usually:

`http://localhost:5173`

## 5. Test the AI Assistant

Send a test request through the Spring Boot backend:

```powershell
curl -X POST http://localhost:8080/api/ai/ask `
  -H "Content-Type: application/json" `
  -d "{\"question\":\"What skills should a Python AI engineer have?\"}"
```

The request flows through Spring Boot to the Python Flask AI service, which communicates with the locally running Ollama model.

## Project Structure

```text
azurehire-ai-starter/
│
├── frontend/
│   └── React + Vite application
│
├── backend/
│   └── Spring Boot REST API
│
├── ai-service/
│   ├── app.py
│   └── requirements.txt
│
└── README.md
```

## Next Implementation Steps

1. Add PDF/DOCX resume parsing.
2. Add job-description extraction.
3. Implement evidence-based candidate/job skill matching.
4. Add ChromaDB retrieval for interview rubrics and job documents.
5. Add multi-agent orchestration using Microsoft Agent Framework.
6. Add MongoDB persistence.
7. Add Azure AI Search / Foundry IQ as an optional cloud retrieval provider.

## Cost Safety

- Uses local Ollama for LLM inference.
- Runs frontend, backend and AI services locally.
- Does not provision or call paid Azure resources.
- MongoDB and ChromaDB are planned integrations.
- Azure integration is intentionally not enabled.

## Future Vision

AzureHire AI aims to evolve into a modular, multi-agent recruitment assistant capable of:

- Resume parsing and information extraction.
- Evidence-based candidate and job skill matching.
- AI-powered candidate evaluation.
- Context-aware recruitment assistance.
- Retrieval-augmented generation for recruitment documents.
- Intelligent recruitment workflows using specialized AI agents.

---

**Built with React, Spring Boot, Python, Flask and Ollama.**
