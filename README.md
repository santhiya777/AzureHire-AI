# AzureHire AI – Starter Project

A local-first starter for a multi-agent recruitment assistant.


4. Commit the changes. GitHub will render the diagram automatically.

### Option 2: Download a PNG image

<Link url="https://mermaid.live/" title="Open Mermaid Live Editor"/>.

1. Paste the Mermaid code into the editor.
2. Preview the architecture.
3. Select **Actions → Export PNG** or **Export SVG**.
4. Save it as `azurehire-architecture.png`.
5. Upload it to your repository, for example, inside `docs/images/`.
6. Display it in README:

```markdown
## Architecture

![AzureHire AI Architecture](docs/images/azurehire-architecture.png)
## Prerequisites
- Java 17 or 21
- Maven 3.9+
- Python 3.10+
- Node.js 20+
- Ollama

## 1. Start Ollama
Install from https://ollama.com/download, then:
```powershell
ollama pull qwen2.5:3b
ollama serve
```
If Ollama is already running as a Windows app, you do not need to run `ollama serve` again.

Planned future architecture
flowchart LR
    DOCS["Resumes & Job Descriptions"]
    PARSE["Document Parsing"]
    MATCH["Evidence-Based Matching"]
    VECTOR["ChromaDB"]
    AGENTS["Microsoft Agent Framework"]
    SEARCH["Azure AI Search / Foundry IQ"]
    OUTPUT["Ranked Candidates & Insights"]

    DOCS --> PARSE
    PARSE --> MATCH
    PARSE --> VECTOR
    VECTOR --> AGENTS
    MATCH --> AGENTS
    SEARCH -. Optional cloud retrieval .-> AGENTS
    AGENTS --> OUTPUT

## 2. Start the Python AI service
```powershell
cd ai-service
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Runs at http://localhost:5001

## 3. Start Spring Boot
Open a second terminal:
```powershell
cd backend
mvn spring-boot:run
```
Runs at http://localhost:8080

Test:
```powershell
curl http://localhost:8080/api/health
```

4. Commit the changes. GitHub will render the diagram automatically.

### Option 2: Download a PNG image

<Link url="https://mermaid.live/" title="Open Mermaid Live Editor"/>.

1. Paste the Mermaid code into the editor.
2. Preview the architecture.
3. Select **Actions → Export PNG** or **Export SVG**.
4. Save it as `azurehire-architecture.png`.
5. Upload it to your repository, for example, inside `docs/images/`.
6. Display it in README:

```markdown
## Architecture

![AzureHire AI Architecture](docs/images/azurehire-architecture.png)
## 4. Start React
Open a third terminal:
```powershell
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (usually http://localhost:5173).

## 5. Test the AI service
```powershell
curl -X POST http://localhost:8080/api/ai/ask -H "Content-Type: application/json" -d "{\"question\":\"What skills should a Python AI engineer have?\"}"
```

## Next implementation steps
1. Add PDF/DOCX resume parsing.
2. Add job-description extraction.
3. Implement evidence-based candidate/job matching.
4. Add ChromaDB retrieval for interview rubrics and job documents.
5. Add multi-agent orchestration using Microsoft Agent Framework.
6. Add MongoDB persistence.
7. Add Azure AI Search / Foundry IQ as an optional cloud retrieval provider.

## Cost safety
The starter uses local Ollama and local services. It does not provision or call paid Azure resources. Azure integration is intentionally not enabled.
