# SpecAgent Studio

**Multi-Agent System for Specification Generation**

SpecAgent Studio transforms product roadmaps into detailed specifications using a multi-agent approach. Each agent handles a specific part of the spec generation process, similar to how different engineers would work on different aspects of a project.

## Overview

The workflow is straightforward: upload a roadmap, answer clarifying questions, and get a detailed specification with states, transitions, and test cases. The system uses multiple specialized agents working together to produce the final output.

## Agents

### MVP Agents (Implemented)

1. **Roadmap Ingestion Agent** ("The Analyst")
   - Parses roadmaps (Confluence, Word docs, text)
   - Extracts actors, flows, integrations, constraints
   - Outputs structured JSON

2. **Gaps & Questions Agent** ("The Interrogator")
   - Finds ambiguities in the roadmap
   - Generates clarifying questions grouped by category
   - Supports multiple rounds of Q&A

3. **Spec Synthesis Agent** ("The Architect")
   - Generates detailed specification
   - States, transitions, invariants
   - Preconditions/postconditions
   - Mermaid diagrams
   - API contracts

4. **Test & Contract Agent** ("The QA Engineer")
   - Generates Given/When/Then scenarios
   - API contract tests
   - Unit/integration test outlines

### Optional Agents (Available)

5. **Domain & Policy Agent** ("The Company Brain")
   - Injects company-specific rules
   - Applies domain policy packs (payments, GDPR, SLAs)
   - Adds constraints and validation checks

6. **Formal Model Agent** ("The Model Checker Buddy")
   - Generates TLA+ specification stubs
   - Creates JSON/YAML state machine definitions
   - Property specifications for verification

7. **Critic Agent** ("The Senior Engineer")
   - Reviews spec for sanity
   - Flags contradictions, missing states
   - Performance and security concerns

## Architecture

```
User → UI → Orchestrator → Agents → LLM Provider
                ↓
         Knowledge Sources
```

The orchestrator coordinates the workflow:
1. Ingestion → structured roadmap
2. Questions → clarifying questions
3. Domain Policy (optional) → domain constraints
4. Spec Synthesis → detailed specification
5. Test Generation → test cases
6. Formal Model (optional) → formal models
7. Review (optional) → review notes

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenAI API key (set in `.env` or environment)

### Running with Docker

1. **Set up environment variables:**
   ```bash
   export OPENAI_API_KEY=your-api-key-here
   ```

2. **Start the services:**
   ```bash
   cd SpecAgent
   docker-compose up -d
   ```

3. **Access the UI:**
   - Open http://localhost:3001 in your browser

### Running Locally

1. **Install dependencies:**
   ```bash
   # API
   cd api
   pip install -r requirements.txt
   
   # UI
   cd ../ui
   npm install
   ```

2. **Start the API:**
   ```bash
   cd api
   export OPENAI_API_KEY=your-api-key-here
   python server.py
   ```

3. **Start the UI:**
   ```bash
   cd ui
   npm run dev
   ```

## Usage

### 1. Upload Roadmap

Paste your roadmap in the UI. Example:
```
Feature: User can book a charging session
Actors: User, Charging Station, Payment Gateway
Workflow: 
  - User selects station
  - Pre-authorizes payment
  - Starts session
  - Ends session
  - Finalizes payment
```

### 2. Answer Questions

The system will generate clarifying questions. Answer them to refine the specification.

### 3. View Specification

See the generated specification with:
- Domain model
- States and transitions
- Invariants
- Mermaid diagrams
- API contracts

### 4. Review Tests

View generated test cases:
- Given/When/Then scenarios
- API contract tests
- Unit test outlines
- Integration test scenarios

## API Endpoints

### Process Roadmap

```bash
POST /api/v1/process-roadmap
Content-Type: application/json

{
  "roadmap": "Feature description...",
  "model": "gpt-4",
  "enable_domain_policy": false,
  "enable_formal_model": false,
  "enable_review": false,
  "stop_at_stage": "questions"
}
```

### Continue Workflow

```bash
POST /api/v1/continue-workflow
Content-Type: application/json

{
  "previous_results": {...},
  "qa_answers": [
    {
      "question_id": "Q1",
      "answer": "Yes, we need SCA",
      "category": "Security"
    }
  ]
}
```

### List Agents

```bash
GET /api/v1/agents
```

## UI Features

- **Roadmap Tab**: Upload and process roadmaps
- **Questions Tab**: Answer clarifying questions
- **Specification Tab**: View generated specification with diagrams
- **Tests Tab**: Review test cases and contracts

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: Required for LLM access
- `API_URL`: API URL for frontend (default: http://localhost:8002)

### Agent Configuration

Agents can be configured in the orchestrator:
- Model selection (default: gpt-4)
- Temperature settings
- Enable/disable optional agents

## Extensibility

Each business unit can plug in its own domain agent:

- **Payments team**: Payment Policy Agent (SCA rules, pre-auth, MIT)
- **Finance team**: Data Quality Agent (reconciliation, aggregations)
- **Mobility/EV**: IoT/Session Agent (session lifecycle, retries, timeouts)

New teams don't need to modify the whole system — they just add or customize a domain agent and keep using the same pipeline.

## Example Output

### Structured Roadmap
```json
{
  "feature_name": "Charging Session Booking",
  "actors": ["User", "Charging Station", "Payment Gateway"],
  "workflows": [...],
  "integrations": [...]
}
```

### Specification
- Domain model with entities and value objects
- States with invariants
- Transitions with preconditions/postconditions
- Mermaid diagrams (state, sequence, flow)
- API contracts

### Tests
- Given/When/Then scenarios
- API contract tests
- Unit test outlines
- Integration scenarios

## Tech Stack

### Backend
- **Python 3.11** - Core programming language
- **FastAPI** - Modern web framework for building APIs
- **Uvicorn** - ASGI server for FastAPI
- **Pydantic** - Data validation using Python type annotations
- **OpenAI API** - LLM provider for agent interactions
- **Python-dotenv** - Environment variable management
- **httpx** - HTTP client library
- **pydantic-settings** - Settings management

### Frontend
- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Axios** - HTTP client for API requests
- **Tailwind CSS** - Utility-first CSS framework
- **PostCSS** - CSS processing
- **Autoprefixer** - CSS vendor prefixing

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Node.js 18** - JavaScript runtime for frontend build

### AI/ML
- **OpenAI GPT-4** - Large language model for agent reasoning
- **Multi-Agent Architecture** - Specialized agents for different tasks

## Development

### Project Structure

```
SpecAgent/
  ├── specagent/              # Core agent system
  │   ├── __init__.py
  │   ├── base_agent.py       # Base agent class
  │   ├── orchestrator.py     # Multi-agent orchestrator
  │   └── agents/             # Agent implementations
  │       ├── roadmap_ingestion.py
  │       ├── gaps_questions.py
  │       ├── spec_synthesis.py
  │       ├── test_contract.py
  │       ├── domain_policy.py
  │       ├── formal_model.py
  │       └── critic.py
  │
  ├── api/                    # FastAPI server
  │   ├── server.py
  │   ├── requirements.txt
  │   └── Dockerfile
  │
  ├── ui/                     # React frontend
  │   ├── src/
  │   │   ├── App.jsx
  │   │   └── components/
  │   ├── package.json
  │   └── Dockerfile
  │
  ├── docker-compose.yml      # Service orchestration
  ├── README.md               # This file
  └── .env.example            # Environment variables template
```

## Future Enhancements

Potential improvements include:
- Integration with Jira, Git, and CI systems
- Full TLA+ model generation
- Automated property verification
- Multi-round Q&A with context
- Export to various formats (Markdown, PDF, etc.)
- Version control for specifications
- Collaborative editing

## License

Part of AI Learning projects.

## Contributing

The system is designed to be extensible. To add a new agent:

1. Create a new agent class that inherits from `SpecAgent`
2. Implement the `get_system_prompt()` and `process()` methods
3. Add the agent to the orchestrator
4. Update the API and UI as needed
