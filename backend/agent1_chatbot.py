"""
Agent 1: RAG-Powered Chatbot Advisor
Uses ChromaDB + Google Gemini for telecom network diagnostics
"""

import os
from typing import List, Dict
import chromadb
from chromadb.config import Settings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from dotenv import load_dotenv
import json
import warnings
import requests
import pandas as pd
from datetime import datetime, timedelta

warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=DeprecationWarning)

load_dotenv()


class TelecomAdvisorAgent:
    """
    Agent 1: Chatbot Advisor
    Answers telecom diagnostic questions using RAG
    """
    
    def __init__(self, knowledge_base_path='../knowledge_base/telecom_causes_solutions.txt', 
                 data_path='../data/processed/network_kpis_full.csv'):
        self.knowledge_base_path = knowledge_base_path
        self.data_path = data_path
        self.collection_name = "telecom_knowledge"
        self.df = None
        
        self.chroma_client = chromadb.Client(Settings(
            persist_directory="../data/chroma_db",
            anonymized_telemetry=False
        ))
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        
        # Check for OpenRouter API key (preferred)
        openrouter_api_key = os.getenv('OPENROUTER_API_KEY')
        gemini_api_key = os.getenv('GEMINI_API_KEY')
        
        if openrouter_api_key:
            self.api_key = openrouter_api_key
            self.api_type = 'openrouter'
            self.model_name = 'openai/gpt-4o-mini'
            self.api_url = 'https://openrouter.ai/api/v1/chat/completions'
            print(f"✓ OpenRouter API configured ({self.model_name})")
        elif gemini_api_key:
            self.api_key = gemini_api_key
            self.api_type = 'gemini'
            self.model_name = 'gemini-1.5-flash'
            self.api_url = f'https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent'
            print("✓ Gemini API configured (gemini-1.5-flash)")
        else:
            self.api_key = None
            self.api_type = None
            self.model_name = None
            print("⚠ No API key found. Set OPENROUTER_API_KEY or GEMINI_API_KEY in .env file")
        
        self.collection = None
        self.is_initialized = False
        self.load_network_data()
    
    def load_network_data(self):
        """Load the actual network KPI dataset"""
        try:
            self.df = pd.read_csv(self.data_path)
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
            print(f"✓ Loaded network data: {len(self.df)} records from {self.df['cell_id'].nunique()} cells")
        except Exception as e:
            print(f"⚠ Could not load network data: {e}")
            self.df = None
    
    def get_dataset_sample(self, n: int = 10, issue_type: str = None) -> str:
        """Get sample rows from dataset"""
        if self.df is None:
            return ""
        
        if issue_type:
            sample_df = self.df[self.df['issue_type'] == issue_type].head(n)
        else:
            sample_df = self.df.tail(n)
        
        # Select key columns for display
        display_cols = ['timestamp', 'cell_id', 'RSRP', 'SINR', 'PRB_DL', 'throughput_DL', 
                        'latency_ms', 'MOS', 'call_drop_rate', 'issue_type', 'severity']
        
        sample_df = sample_df[display_cols]
        
        # Convert to formatted string
        result = f"\nSAMPLE DATA ({len(sample_df)} rows):\n"
        result += sample_df.to_string(index=False)
        return result
    
    def query_specific_issues(self, issue_type: str = None) -> str:
        """Query specific issues from dataset"""
        if self.df is None:
            return ""
        
        if issue_type:
            issues = self.df[self.df['issue_type'] == issue_type]
            return f"\n{issue_type} Issues: {len(issues)} occurrences in dataset"
        return ""
    
    def analyze_dataset(self) -> str:
        """Generate analysis of the actual dataset"""
        if self.df is None:
            return "No dataset available for analysis."
        
        # Calculate statistics
        total_records = len(self.df)
        num_cells = self.df['cell_id'].nunique()
        date_range = f"{self.df['timestamp'].min()} to {self.df['timestamp'].max()}"
        
        # Issue distribution
        issue_dist = self.df['issue_type'].value_counts().to_dict()
        severity_dist = self.df['severity'].value_counts().to_dict()
        
        # Recent issues (last 24 hours)
        latest_time = self.df['timestamp'].max()
        cutoff_time = latest_time - timedelta(hours=24)
        recent_df = self.df[self.df['timestamp'] >= cutoff_time]
        recent_issues = recent_df[recent_df['issue_type'] != 'Normal']
        
        # KPI averages for problem records
        problem_cells = self.df[self.df['severity'].isin(['CRITICAL', 'HIGH'])]['cell_id'].unique()
        problem_df = self.df[self.df['severity'].isin(['CRITICAL', 'HIGH'])]
        
        analysis = f"""DATASET ANALYSIS:
Total Records: {total_records:,}
Cells Monitored: {num_cells}
Date Range: {date_range}

ISSUE DISTRIBUTION:
{json.dumps(issue_dist, indent=2)}

SEVERITY BREAKDOWN:
{json.dumps(severity_dist, indent=2)}

RECENT 24H ISSUES: {len(recent_issues)} problems detected
- Critical: {len(recent_df[recent_df['severity'] == 'CRITICAL'])}
- High: {len(recent_df[recent_df['severity'] == 'HIGH'])}
- Medium: {len(recent_df[recent_df['severity'] == 'MEDIUM'])}

CELLS WITH CRITICAL/HIGH ISSUES: {len(problem_cells)} cells
Top problem cells: {', '.join(list(problem_cells)[:5])}

AVERAGE KPIs (Problem Records):
- RSRP: {problem_df['RSRP'].mean():.1f} dBm
- SINR: {problem_df['SINR'].mean():.1f} dB
- PRB_DL: {problem_df['PRB_DL'].mean():.1f}%
- Latency: {problem_df['latency_ms'].mean():.1f} ms
- MOS: {problem_df['MOS'].mean():.2f}
"""
        return analysis
    
    def load_knowledge_base(self) -> str:
        """Load the telecom knowledge base"""
        try:
            with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"✓ Loaded knowledge base: {len(content)} characters")
            return content
        except FileNotFoundError:
            print(f"✗ Knowledge base not found: {self.knowledge_base_path}")
            return ""
    
    def chunk_documents(self, text: str) -> List[Dict[str, str]]:
        """Split knowledge base into semantic chunks"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""]
        )
        
        chunks = text_splitter.split_text(text)
        
        documents = []
        for idx, chunk in enumerate(chunks):
            documents.append({
                'id': f'chunk_{idx}',
                'text': chunk,
                'metadata': {'chunk_id': idx, 'source': 'knowledge_base'}
            })
        
        print(f"✓ Created {len(documents)} chunks")
        return documents
    
    def initialize_vector_db(self):
        """Initialize ChromaDB with knowledge base"""
        print("\nInitializing vector database...")
        
        try:
            self.collection = self.chroma_client.get_collection(self.collection_name)
            print(f"✓ Using existing collection: {self.collection_name}")
            self.is_initialized = True
            return
        except:
            pass
        
        knowledge_text = self.load_knowledge_base()
        
        if not knowledge_text:
            print("✗ Cannot initialize without knowledge base")
            return
        
        documents = self.chunk_documents(knowledge_text)
        
        self.collection = self.chroma_client.create_collection(
            name=self.collection_name,
            metadata={"description": "Telecom network diagnostics knowledge base"}
        )
        
        texts = [doc['text'] for doc in documents]
        ids = [doc['id'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]
        
        embeddings_list = self.embeddings.embed_documents(texts)
        
        self.collection.add(
            embeddings=embeddings_list,
            documents=texts,
            ids=ids,
            metadatas=metadatas
        )
        
        print(f"✓ ChromaDB initialized with {len(documents)} chunks")
        self.is_initialized = True
    
    def get_relevant_context(self, query: str, top_k: int = 3) -> List[str]:
        """Retrieve relevant context from vector DB"""
        if not self.is_initialized:
            print("⚠ Vector DB not initialized")
            return []
        
        query_embedding = self.embeddings.embed_query(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        if results and results['documents']:
            return results['documents'][0]
        return []
    
    def generate_response(self, query: str, context: List[str]) -> str:
        """Generate response using AI API (OpenRouter or Gemini)"""
        if not self.api_key:
            return "Error: No API key configured. Please add OPENROUTER_API_KEY or GEMINI_API_KEY to .env file."
        
        context_text = "\n\n".join(context)
        
        # Check if user is asking about their dataset
        dataset_keywords = ['my data', 'dataset', 'how many', 'show me', 'statistics', 'current network', 'cells', 'top', 'rows', 'sample']
        asking_about_data = any(keyword in query.lower() for keyword in dataset_keywords)
        
        # Check if asking for data rows
        show_rows = any(word in query.lower() for word in ['top', 'rows', 'sample', 'show', 'display'])
        
        # Include dataset analysis if relevant
        dataset_context = ""
        if asking_about_data and self.df is not None:
            dataset_context = f"\n\nACTUAL NETWORK DATA ANALYSIS:\n{self.analyze_dataset()}\n"
            
            # Add sample rows if requested
            if show_rows:
                dataset_context += f"\n{self.get_dataset_sample(n=10)}\n"
        
        system_prompt = """You are an expert telecom network engineer assistant specializing in 4G/5G network diagnostics and optimization. You have access to both telecom knowledge and actual network data."""
        
        user_prompt = f"""CONTEXT FROM KNOWLEDGE BASE:
{context_text}
{dataset_context}
USER QUESTION:
{query}

INSTRUCTIONS:
1. Use the provided context to answer the question accurately
2. If asked about data/dataset, use the ACTUAL NETWORK DATA ANALYSIS section
3. If the question is about network issues, identify:
   - The root causes
   - The relevant KPI thresholds
   - Specific actionable solutions
4. Be concise but thorough
5. If multiple solutions exist, prioritize them (quick wins first, then infrastructure changes)
6. Use technical terminology but explain when necessary
7. If the context doesn't contain the answer, say so clearly

ANSWER:"""
        
        try:
            if self.api_type == 'openrouter':
                # OpenRouter API (OpenAI-compatible format)
                headers = {
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json',
                    'HTTP-Referer': 'http://localhost:5173',
                    'X-Title': 'QoS Buddy'
                }
                
                data = {
                    'model': self.model_name,
                    'messages': [
                        {'role': 'system', 'content': system_prompt},
                        {'role': 'user', 'content': user_prompt}
                    ],
                    'temperature': 0.7,
                    'max_tokens': 1000
                }
                
                print(f"[DEBUG] Calling OpenRouter with model: {self.model_name}")
                response = requests.post(self.api_url, headers=headers, json=data, timeout=30)
                print(f"[DEBUG] Response status: {response.status_code}")
                
                if response.status_code != 200:
                    print(f"[DEBUG] Response body: {response.text}")
                
                response.raise_for_status()
                result = response.json()
                return result['choices'][0]['message']['content']
                
            else:
                # Gemini Direct API
                headers = {
                    'Content-Type': 'application/json'
                }
                
                data = {
                    'contents': [{
                        'parts': [{'text': f"{system_prompt}\n\n{user_prompt}"}]
                    }]
                }
                
                url = f'{self.api_url}?key={self.api_key}'
                response = requests.post(url, headers=headers, json=data, timeout=30)
                response.raise_for_status()
                
                return response.json()['candidates'][0]['content']['parts'][0]['text']
                
        except requests.exceptions.HTTPError as e:
            return f"HTTP Error: {e.response.status_code} - {e.response.text}"
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def query(self, user_question: str) -> Dict[str, any]:
        """
        Main query method - RAG pipeline
        Returns response with context and metadata
        """
        if not self.is_initialized:
            self.initialize_vector_db()
        
        relevant_context = self.get_relevant_context(user_question, top_k=3)
        
        if not relevant_context:
            return {
                'question': user_question,
                'answer': "I don't have enough information to answer this question. Please check the knowledge base.",
                'context': [],
                'success': False
            }
        
        answer = self.generate_response(user_question, relevant_context)
        
        return {
            'question': user_question,
            'answer': answer,
            'context': relevant_context,
            'success': True
        }
    
    def chat(self, user_input: str) -> str:
        """Simple chat interface"""
        result = self.query(user_input)
        return result['answer']


def test_agent():
    """Test the chatbot agent with sample queries"""
    print("="*70)
    print("TESTING AGENT 1: TELECOM ADVISOR CHATBOT")
    print("="*70)
    
    agent = TelecomAdvisorAgent()
    agent.initialize_vector_db()
    
    test_queries = [
        "Why is my MOS low on a cell?",
        "How to fix high call drop rate?",
        "What causes handover failures?",
        "My PRB is over 85%, what should I do?",
        "How to improve throughput?"
    ]
    
    for query in test_queries:
        print(f"\n{'='*70}")
        print(f"Q: {query}")
        print(f"{'='*70}")
        
        result = agent.query(query)
        
        print(f"\nA: {result['answer']}")
        print(f"\n[Context used: {len(result['context'])} chunks]")


if __name__ == "__main__":
    test_agent()
