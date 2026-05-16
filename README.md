# Auren: Adaptive Cognitive Companion

A high-fidelity behavioral intelligence system designed to track, analyze, and evolve cognitive states through agentic loops. Auren combines a **Radiant Light** aesthetic with a sophisticated **Python/FastAPI** backend and a **Next.js** neural dashboard.

## 🌌 Core Architecture

### 🧠 The Brain (Backend)
- **FastAPI Gateway**: High-performance REST API for cognitive data ingestion.
- **Agentic Loop**: 
  - **AnalysisAgent**: Extracts behavioral signals using Gemini V2.
  - **AuditAgent**: Synthesizes binary cognitive vectors into human-readable narratives.
  - **RecommendationAgent**: Matches environmental context with current state for optimal interventions.
- **State Evolution**: A token-optimized binary intelligence system (SQLite/SQLAlchemy).
- **Single-Pass Synthesis**: Integrated caching for zero-latency dashboard refreshes.

### 🎨 The Dashboard (Frontend)
- **Radiant Light Theme**: Pastel glassmorphism with high-shadow elevation.
- **Neural Burst VFX**: Starry celebration effects on journal submission (Framer Motion).
- **Responsive Metrics**: Real-time SVG sparklines and grounded cognitive flow bars.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- Gemini API Key

### Installation

1. **Backend Setup**
   ```bash
   cd backend
   uv venv
   uv sync
   uv run uvicorn main:app --reload
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## 🛠️ Operational Audit
Behavioral logs are stored locally in `backend/logs/auren.log`. These logs provide a structured, tagged audit trail of the agentic loops, including:
- `[TOOL_INVOCATION]`: Real-time tracking of database tools.
- `[LLM_QUERY]`: Deep traces of cognitive synthesis.
- `[TXN-ID]`: Unique transaction IDs for tracing every thought process.

## 🛡️ License
Private / Proprietary - Auren Behavioral Intelligence Labs.
