#!/usr/bin/env python3
"""
MCP Server for Bank of Anthos AI Agents
Provides API bridge between AI agents and existing Bank of Anthos microservices
"""

import asyncio
import json
import logging
import os
from typing import Any, Dict, List, Optional
from datetime import datetime

import httpx
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Bank of Anthos MCP Server",
    description="Model Context Protocol server for AI agents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
BANK_OF_ANTHOS_CONFIG = {
    "frontend_url": os.getenv("FRONTEND_URL", "http://frontend:8080"),
    "ledger_writer_url": os.getenv("LEDGER_WRITER_URL", "http://ledgerwriter:8080"),
    "balance_reader_url": os.getenv("BALANCE_READER_URL", "http://balancereader:8080"),
    "transaction_history_url": os.getenv("TRANSACTION_HISTORY_URL", "http://transactionhistory:8080"),
    "user_service_url": os.getenv("USER_SERVICE_URL", "http://userservice:8080"),
    "contacts_url": os.getenv("CONTACTS_URL", "http://contacts:8080"),
}

# Initialize Google AI
genai.configure(api_key=os.getenv("GOOGLE_AI_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

# Pydantic models
class TransactionRequest(BaseModel):
    fromAccountNum: str
    fromRoutingNum: str
    toAccountNum: str
    toRoutingNum: str
    amount: int
    uuid: str

class ContactRequest(BaseModel):
    label: str
    account_num: str
    routing_num: str
    is_external: bool = False

class AIAgentRequest(BaseModel):
    agent_type: str
    user_token: str
    query: str
    context: Optional[Dict[str, Any]] = None

class AIAgentResponse(BaseModel):
    response: str
    confidence: float
    suggestions: Optional[List[str]] = None
    data: Optional[Dict[str, Any]] = None

# HTTP client for Bank of Anthos services
async def get_bank_service_client():
    return httpx.AsyncClient(timeout=30.0)

# Dependency to get HTTP client
async def get_client():
    async with get_bank_service_client() as client:
        yield client

class BankOfAnthosMCP:
    """Model Context Protocol implementation for Bank of Anthos"""
    
    def __init__(self):
        self.config = BANK_OF_ANTHOS_CONFIG
        self.model = model
    
    async def get_user_balance(self, client: httpx.AsyncClient, token: str, account_id: str) -> Dict[str, Any]:
        """Get user account balance"""
        try:
            headers = {"Authorization": f"Bearer {token}"}
            response = await client.get(
                f"{self.config['balance_reader_url']}/balances/{account_id}",
                headers=headers
            )
            response.raise_for_status()
            return {"balance": response.json(), "status": "success"}
        except Exception as e:
            logger.error(f"Error getting balance: {e}")
            return {"error": str(e), "status": "error"}
    
    async def get_transaction_history(self, client: httpx.AsyncClient, token: str, account_id: str) -> Dict[str, Any]:
        """Get user transaction history"""
        try:
            headers = {"Authorization": f"Bearer {token}"}
            response = await client.get(
                f"{self.config['transaction_history_url']}/transactions/{account_id}",
                headers=headers
            )
            response.raise_for_status()
            return {"transactions": response.json(), "status": "success"}
        except Exception as e:
            logger.error(f"Error getting transaction history: {e}")
            return {"error": str(e), "status": "error"}
    
    async def get_user_contacts(self, client: httpx.AsyncClient, token: str, username: str) -> Dict[str, Any]:
        """Get user contacts"""
        try:
            headers = {"Authorization": f"Bearer {token}"}
            response = await client.get(
                f"{self.config['contacts_url']}/contacts/{username}",
                headers=headers
            )
            response.raise_for_status()
            return {"contacts": response.json(), "status": "success"}
        except Exception as e:
            logger.error(f"Error getting contacts: {e}")
            return {"error": str(e), "status": "error"}
    
    async def submit_transaction(self, client: httpx.AsyncClient, token: str, transaction: TransactionRequest) -> Dict[str, Any]:
        """Submit a new transaction"""
        try:
            headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
            response = await client.post(
                f"{self.config['ledger_writer_url']}/transactions",
                json=transaction.dict(),
                headers=headers
            )
            response.raise_for_status()
            return {"status": "success", "message": "Transaction submitted"}
        except Exception as e:
            logger.error(f"Error submitting transaction: {e}")
            return {"error": str(e), "status": "error"}
    
    async def add_contact(self, client: httpx.AsyncClient, token: str, username: str, contact: ContactRequest) -> Dict[str, Any]:
        """Add a new contact"""
        try:
            headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
            response = await client.post(
                f"{self.config['contacts_url']}/contacts/{username}",
                json=contact.dict(),
                headers=headers
            )
            response.raise_for_status()
            return {"status": "success", "message": "Contact added"}
        except Exception as e:
            logger.error(f"Error adding contact: {e}")
            return {"error": str(e), "status": "error"}

# Initialize MCP instance
mcp = BankOfAnthosMCP()

# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/version")
async def version():
    """Version endpoint"""
    return {"version": "1.0.0", "service": "bank-of-anthos-mcp-server"}

@app.post("/mcp/get_balance")
async def get_balance(
    account_id: str,
    authorization: str = Header(..., alias="Authorization"),
    client: httpx.AsyncClient = Depends(get_client)
):
    """Get account balance via MCP"""
    token = authorization.replace("Bearer ", "")
    result = await mcp.get_user_balance(client, token, account_id)
    return result

@app.post("/mcp/get_transactions")
async def get_transactions(
    account_id: str,
    authorization: str = Header(..., alias="Authorization"),
    client: httpx.AsyncClient = Depends(get_client)
):
    """Get transaction history via MCP"""
    token = authorization.replace("Bearer ", "")
    result = await mcp.get_transaction_history(client, token, account_id)
    return result

@app.post("/mcp/get_contacts")
async def get_contacts(
    username: str,
    authorization: str = Header(..., alias="Authorization"),
    client: httpx.AsyncClient = Depends(get_client)
):
    """Get user contacts via MCP"""
    token = authorization.replace("Bearer ", "")
    result = await mcp.get_user_contacts(client, token, username)
    return result

@app.post("/mcp/submit_transaction")
async def submit_transaction(
    transaction: TransactionRequest,
    authorization: str = Header(..., alias="Authorization"),
    client: httpx.AsyncClient = Depends(get_client)
):
    """Submit transaction via MCP"""
    token = authorization.replace("Bearer ", "")
    result = await mcp.submit_transaction(client, token, transaction)
    return result

@app.post("/mcp/add_contact")
async def add_contact(
    username: str,
    contact: ContactRequest,
    authorization: str = Header(..., alias="Authorization"),
    client: httpx.AsyncClient = Depends(get_client)
):
    """Add contact via MCP"""
    token = authorization.replace("Bearer ", "")
    result = await mcp.add_contact(client, token, username, contact)
    return result

@app.post("/ai/agent", response_model=AIAgentResponse)
async def ai_agent_endpoint(
    request: AIAgentRequest,
    client: httpx.AsyncClient = Depends(get_client)
):
    """Main AI agent endpoint that processes requests using Gemini"""
    try:
        # Extract token and account info
        token = request.user_token.replace("Bearer ", "")
        
        # Get user context from Bank of Anthos
        # This is a simplified example - in practice, you'd decode the JWT to get account info
        account_id = "demo-account"  # Would be extracted from JWT
        
        # Gather context data
        balance_data = await mcp.get_user_balance(client, token, account_id)
        transaction_data = await mcp.get_transaction_history(client, token, account_id)
        
        # Prepare context for AI
        context = {
            "agent_type": request.agent_type,
            "user_query": request.query,
            "balance": balance_data,
            "transactions": transaction_data,
            "timestamp": datetime.now().isoformat()
        }
        
        # Generate AI response using Gemini
        prompt = f"""
        You are a {request.agent_type} AI agent for Bank of Anthos.
        
        User Query: {request.query}
        
        Context Data:
        - Balance: {balance_data}
        - Recent Transactions: {transaction_data}
        
        Provide a helpful, accurate response based on the banking data.
        Include confidence score (0-1) and any relevant suggestions.
        """
        
        response = self.model.generate_content(prompt)
        
        return AIAgentResponse(
            response=response.text,
            confidence=0.85,  # Would be calculated based on response quality
            suggestions=["Check your spending patterns", "Consider setting up alerts"],
            data=context
        )
        
    except Exception as e:
        logger.error(f"Error in AI agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)

