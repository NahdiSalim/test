# QoS Buddy - Setup Guide

## Prerequisites

- **Python 3.11** (recommended - 3.13 has compatibility issues)
- Node.js 18+ and npm
- Git (optional)

## Step 1: Get Google Gemini API Key (FREE)

Agent 1 (Chatbot) requires a Gemini API key:

1. Visit **https://makersuite.google.com/app/apikey** or **https://aistudio.google.com/app/apikey**
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)
5. Save it - you'll need it in Step 3

**Free Tier Limits:**
- 60 requests per minute
- 1,500 requests per day
- No credit card required
- Sufficient for student projects

## Step 2: Install Python Dependencies

```bash
cd backend
pip install -r ../requirements.txt
```

This installs:
- FastAPI (backend API)
- LangChain & ChromaDB (Agent 1 RAG)
- Scikit-learn, LightGBM (Agent 2 diagnostics)
- Google Generative AI (Gemini)

**Installation time:** ~5-10 minutes

## Step 3: Configure Environment Variables

1. Copy the example environment file:
```bash
copy .env.example .env
```

2. Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY=AIza_your_actual_key_here
```

## Step 4: Generate Data & Initialize Agents

```bash
cd backend

# Generate synthetic network KPI data
python data_generator.py

# Run data pipeline (clean & prepare data)
python data_pipeline.py

# Test Agent 1 (optional)
python agent1_chatbot.py

# Test Agent 2 (optional)
python agent2_diagnostic.py
```

## Step 5: Start Backend Server

```bash
cd backend
python main.py
```

The API will be available at:
- **API:** http://localhost:8000
- **Docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/health

## Step 6: Install Frontend Dependencies

Open a new terminal:

```bash
cd frontend
npm install
```

## Step 7: Start Frontend Dashboard

```bash
npm run dev
```

The dashboard will open at: **http://localhost:5173**

## Verification

### Test Agent 1 (Chatbot):
Visit http://localhost:8000/docs and test the `/api/chat` endpoint:
```json
{
  "message": "Why is my MOS low?"
}
```

### Test Agent 2 (Diagnostics):
Visit http://localhost:8000/docs and test `/api/diagnostics/latest`

### Test Dashboard:
Open http://localhost:5173 in your browser

## Troubleshooting

### "Gemini API Error"
- Verify your API key is correct in `.env`
- Check you haven't exceeded free tier limits (60 req/min)
- Visit https://aistudio.google.com to check API status

### "No data available"
- Run `python data_generator.py` first
- Check that `data/synthetic/network_kpis_synthetic.csv` exists
- Run `python data_pipeline.py` to process data

### "ChromaDB error"
- Delete `data/chroma_db` folder and restart
- Agent will recreate the vector database

### Frontend won't connect to backend
- Verify backend is running on port 8000
- Check CORS settings in `backend/main.py`
- Verify `VITE_API_URL` in frontend `.env`

## Project Structure

```
qos-buddy/
├── backend/
│   ├── agent1_chatbot.py       # RAG chatbot
│   ├── agent2_diagnostic.py    # Diagnostic worker
│   ├── main.py                 # FastAPI server
│   ├── scheduler.py            # Background tasks
│   ├── data_generator.py       # Synthetic data
│   └── data_pipeline.py        # Data processing
├── frontend/
│   └── (React app)
├── data/
│   ├── synthetic/              # Generated data
│   ├── processed/              # Clean data
│   └── chroma_db/              # Vector database
├── knowledge_base/
│   └── telecom_causes_solutions.txt
├── models/                     # Trained ML models
├── requirements.txt
├── .env                        # Your configuration
└── README.md
```

## For Development

### Backend (Hot Reload):
```bash
cd backend
uvicorn main:app --reload
```

### Frontend (Hot Reload):
```bash
cd frontend
npm run dev
```

## For Production

See `DEPLOYMENT.md` for production deployment instructions (Vercel + Railway).

## Support

For issues or questions:
- Check the API documentation at http://localhost:8000/docs
- Review agent logs in the console
- Verify all dependencies are installed correctly
