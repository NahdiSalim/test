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
import google.generativeai as genai
from dotenv import load_dotenv
import json
import warnings

warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=DeprecationWarning)

load_dotenv()


class TelecomAdvisorAgent:
    """
    Agent 1: Chatbot Advisor
    Answers telecom diagnostic questions using RAG
    """
    
    def __init__(self, knowledge_base_path='../knowledge_base/telecom_causes_solutions.txt'):
        self.knowledge_base_path = knowledge_base_path
        self.collection_name = "telecom_knowledge"
        
        self.chroma_client = chromadb.Client(Settings(
            persist_directory="../data/chroma_db",
            anonymized_telemetry=False
        ))
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        
        gemini_api_key = os.getenv('GEMINI_API_KEY')
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            print("✓ Gemini API configured")
        else:
            self.model = None
            print("⚠ GEMINI_API_KEY not found in .env file")
        
        self.collection = None
        self.is_initialized = False
    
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
        """Generate response using Gemini API"""
        if not self.model:
            return "Error: Gemini API not configured. Please add GEMINI_API_KEY to .env file."
        
        context_text = "\n\n".join(context)
        
        prompt = f"""You are an expert telecom network engineer assistant specializing in 4G/5G network diagnostics and optimization.

CONTEXT FROM KNOWLEDGE BASE:
{context_text}

USER QUESTION:
{query}

INSTRUCTIONS:
1. Use the provided context to answer the question accurately
2. If the question is about network issues, identify:
   - The root causes
   - The relevant KPI thresholds
   - Specific actionable solutions
3. Be concise but thorough
4. If multiple solutions exist, prioritize them (quick wins first, then infrastructure changes)
5. Use technical terminology but explain when necessary
6. If the context doesn't contain the answer, say so clearly

ANSWER:"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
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
