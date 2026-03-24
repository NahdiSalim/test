"""
FastAPI Backend for QoS Buddy
Exposes both Agent 1 (Chatbot) and Agent 2 (Diagnostic) via REST API
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import uvicorn
import os
import sys

from agent1_chatbot import TelecomAdvisorAgent
from agent2_diagnostic import DiagnosticAgent

app = FastAPI(
    title="QoS Buddy API",
    description="Multi-Agent Telecom Network Diagnostic System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent1 = None
agent2 = None


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    context: List[str]
    success: bool
    timestamp: str


class AnalyzeRequest(BaseModel):
    time_window_hours: Optional[int] = 1


@app.on_event("startup")
async def startup_event():
    """Initialize agents on startup"""
    global agent1, agent2
    
    print("="*70)
    print("INITIALIZING QoS BUDDY BACKEND")
    print("="*70)
    
    try:
        print("\n[1/2] Initializing Agent 1 (Chatbot Advisor)...")
        agent1 = TelecomAdvisorAgent()
        agent1.initialize_vector_db()
        print("✓ Agent 1 ready")
    except Exception as e:
        print(f"✗ Agent 1 initialization failed: {e}")
        agent1 = None
    
    try:
        print("\n[2/2] Initializing Agent 2 (Diagnostic Worker)...")
        agent2 = DiagnosticAgent()
        print("✓ Agent 2 ready")
    except Exception as e:
        print(f"✗ Agent 2 initialization failed: {e}")
        agent2 = None
    
    print("\n" + "="*70)
    print("QoS BUDDY BACKEND READY")
    print("="*70)
    print(f"API Documentation: http://localhost:8000/docs")
    print(f"Health Check: http://localhost:8000/health")
    print("="*70 + "\n")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "QoS Buddy API",
        "version": "1.0.0",
        "status": "online",
        "agents": {
            "agent1_chatbot": agent1 is not None,
            "agent2_diagnostic": agent2 is not None
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agents": {
            "agent1": "online" if agent1 else "offline",
            "agent2": "online" if agent2 else "offline"
        }
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Agent 1: Chat with the telecom advisor
    Ask questions about network issues, causes, and solutions
    """
    if not agent1:
        raise HTTPException(status_code=503, detail="Agent 1 (Chatbot) not available")
    
    try:
        result = agent1.query(request.message)
        
        return ChatResponse(
            answer=result['answer'],
            context=result['context'],
            success=result['success'],
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@app.get("/api/diagnostics/latest")
async def get_latest_diagnostics(limit: int = 20):
    """
    Agent 2: Get latest diagnostic alerts
    """
    if not agent2:
        raise HTTPException(status_code=503, detail="Agent 2 (Diagnostic) not available")
    
    try:
        alerts = agent2.get_latest_alerts(n=limit)
        
        return {
            "alerts": alerts,
            "count": len(alerts),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diagnostic error: {str(e)}")


@app.post("/api/diagnostics/analyze")
async def trigger_analysis(request: AnalyzeRequest):
    """
    Agent 2: Trigger manual diagnostic analysis
    """
    if not agent2:
        raise HTTPException(status_code=503, detail="Agent 2 (Diagnostic) not available")
    
    try:
        df = agent2.load_data()
        if df is None:
            raise HTTPException(status_code=404, detail="No data available for analysis")
        
        alerts = agent2.analyze_batch(df, time_window_hours=request.time_window_hours)
        
        return {
            "alerts": alerts,
            "count": len(alerts),
            "time_window_hours": request.time_window_hours,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


@app.get("/api/kpis/realtime")
async def get_realtime_kpis(limit: int = 100):
    """
    Get real-time KPI measurements for dashboard visualization
    """
    if not agent2:
        raise HTTPException(status_code=503, detail="Agent 2 not available")
    
    try:
        kpis = agent2.get_realtime_kpis(limit=limit)
        
        return {
            "kpis": kpis,
            "count": len(kpis),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"KPI retrieval error: {str(e)}")


@app.get("/api/cells/{cell_id}/status")
async def get_cell_status(cell_id: str):
    """
    Get status and diagnostics for a specific cell
    """
    if not agent2:
        raise HTTPException(status_code=503, detail="Agent 2 not available")
    
    try:
        status = agent2.get_cell_status(cell_id)
        
        if 'error' in status:
            raise HTTPException(status_code=404, detail=status['error'])
        
        return status
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/api/summary")
async def get_summary():
    """
    Get comprehensive system summary
    """
    if not agent2:
        raise HTTPException(status_code=503, detail="Agent 2 not available")
    
    try:
        summary = agent2.generate_summary_report()
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary error: {str(e)}")


@app.get("/api/cells/list")
async def list_cells():
    """
    Get list of all monitored cells
    """
    if not agent2:
        raise HTTPException(status_code=503, detail="Agent 2 not available")
    
    try:
        df = agent2.load_data()
        if df is None:
            raise HTTPException(status_code=404, detail="No data available")
        
        cells = df['cell_id'].unique().tolist()
        
        return {
            "cells": cells,
            "count": len(cells)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


if __name__ == "__main__":
    print("\n🚀 Starting QoS Buddy Backend Server...")
    print("📡 Agent 1: Chatbot Advisor (RAG)")
    print("🔍 Agent 2: Diagnostic Worker (Autonomous)\n")
    
    # Check if we should use reload mode
    use_reload = os.getenv("DEV_MODE", "false").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=use_reload,
        reload_excludes=["../data/*", "*.db", "*.sqlite"] if use_reload else None,
        log_level="info"
    )
