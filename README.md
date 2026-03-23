# QoS Buddy - Multi-Agent Telecom Diagnostic System

![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-18-61dafb)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688)

**QoS Buddy** is an intelligent multi-agent system for proactive Quality of Service (QoS) monitoring and diagnostics in telecom networks (4G/5G).

## Features

- **Agent 1: RAG-Powered Chatbot** - AI advisor using Google Gemini for network troubleshooting
- **Agent 2: Autonomous Diagnostics** - Real-time network KPI monitoring and issue detection
- **Interactive Dashboard** - React-based UI with live charts and alerts
- **Knowledge Base** - Telecom-specific diagnostic knowledge and solutions

## Tech Stack

**Backend:**
- Python 3.11
- FastAPI (REST API)
- LangChain + ChromaDB (RAG)
- Google Gemini API
- Scikit-learn, LightGBM (ML models)

**Frontend:**
- React 18
- Vite
- Tailwind CSS
- Recharts (data visualization)
- Axios

## Quick Start

### Prerequisites

- Python 3.11
- Node.js 18+
- Google Gemini API Key (free at [aistudio.google.com](https://aistudio.google.com/app/apikey))

### Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   copy .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

3. **Generate data and initialize:**
   ```bash
   cd backend
   python data_generator.py
   python data_pipeline.py
   ```

4. **Start backend:**
   ```bash
   cd backend
   python main.py
   ```

5. **Start frontend (new terminal):**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

6. **Access the application:**
   - Dashboard: http://localhost:5173
   - API Docs: http://localhost:8000/docs

## Project Structure

```
qos-buddy/
├── backend/              # FastAPI backend and agents
│   ├── main.py          # Main API server
│   ├── agent1_chatbot.py      # RAG chatbot
│   └── agent2_diagnostic.py   # Diagnostic worker
├── frontend/            # React dashboard
├── knowledge_base/      # Telecom documentation
├── .env.example         # Environment template
├── requirements.txt     # Python dependencies
└── SETUP_GUIDE.md      # Detailed setup instructions
```

## Documentation

- [SETUP_GUIDE.md](./SETUP_GUIDE.md) - Detailed installation and configuration guide

## Academic Context

Developed at **Esprit School of Engineering, Tunisia**  
PIDEV - 4DS8 | Academic Year 2025-2026

## Contributors

- **Azzabi Eya** - Solution Architect
- **Trabelsi Tassnim** - Solution Architect
- **Rachdi Eya** - Data Scientist
- **Omrani Doua** - Data Scientist
- **Rabeh Mohamed** - Project Lead
- **Idi Eya** - Project Manager

## License

Academic project for Esprit School of Engineering.
