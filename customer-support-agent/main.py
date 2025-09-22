#!/usr/bin/env python3
"""
Customer Support AI Agent for Bank of Anthos
Provides intelligent customer service using Google Gemini
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
import httpx
import google.generativeai as genai
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from jose import jwt

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Customer Support Agent", version="1.0.0")

# Configuration
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://mcp-server:8080")
GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")

# Initialize Google AI
genai.configure(api_key=GOOGLE_AI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Pydantic models
class SupportRequest(BaseModel):
    user_token: str
    query: str
    context: Optional[Dict[str, Any]] = None
    priority: str = "normal"  # low, normal, high, urgent

class SupportResponse(BaseModel):
    response: str
    confidence: float
    suggested_actions: List[str]
    account_info: Optional[Dict[str, Any]] = None
    related_transactions: Optional[List[Dict]] = None
    escalation_needed: bool = False
    follow_up_required: bool = False

class CustomerSupportAgent:
    """Customer Support AI Agent using Google Gemini"""
    
    def __init__(self):
        self.model = model
        self.mcp_url = MCP_SERVER_URL
        self.support_knowledge_base = {
            "balance": "account balance, current balance, how much money",
            "transactions": "transaction history, recent transactions, payment history",
            "transfer": "send money, transfer funds, payment",
            "deposit": "add money, deposit funds, incoming payment",
            "contact": "add contact, manage contacts, recipient",
            "security": "security, fraud, suspicious activity",
            "account": "account information, account details, profile"
        }
    
    async def process_support_request(self, client: httpx.AsyncClient, token: str, query: str, context: Optional[Dict] = None) -> SupportResponse:
        """Process customer support request"""
        try:
            # Decode JWT to get user information
            user_info = self._decode_token(token)
            account_id = user_info.get("acct", "unknown")
            username = user_info.get("user", "unknown")
            
            # Gather relevant account data
            account_data = await self._gather_account_data(client, token, account_id, username)
            
            # Classify the query type
            query_type = self._classify_query(query)
            
            # Generate AI response
            ai_response = await self._generate_support_response(
                query, query_type, account_data, context
            )
            
            # Determine if escalation is needed
            escalation_needed = self._needs_escalation(query, ai_response.get("confidence", 0.5))
            
            return SupportResponse(
                response=ai_response.get("response", "I'm here to help with your banking needs."),
                confidence=ai_response.get("confidence", 0.8),
                suggested_actions=ai_response.get("suggested_actions", []),
                account_info=account_data.get("account_info"),
                related_transactions=account_data.get("recent_transactions"),
                escalation_needed=escalation_needed,
                follow_up_required=ai_response.get("follow_up_required", False)
            )
            
        except Exception as e:
            logger.error(f"Error processing support request: {e}")
            raise HTTPException(status_code=500, detail=f"Support request failed: {str(e)}")
    
    def _decode_token(self, token: str) -> Dict[str, Any]:
        """Decode JWT token to get user information"""
        try:
            # In production, verify signature properly
            decoded = jwt.decode(token, options={"verify_signature": False})
            return decoded
        except Exception as e:
            logger.error(f"Error decoding token: {e}")
            return {"acct": "demo-account", "user": "demo-user"}
    
    async def _gather_account_data(self, client: httpx.AsyncClient, token: str, account_id: str, username: str) -> Dict[str, Any]:
        """Gather relevant account data for support context"""
        try:
            # Get balance
            balance_response = await client.get(
                f"{self.mcp_url}/mcp/get_balance",
                params={"account_id": account_id},
                headers={"Authorization": f"Bearer {token}"}
            )
            
            # Get recent transactions
            transactions_response = await client.get(
                f"{self.mcp_url}/mcp/get_transactions",
                params={"account_id": account_id},
                headers={"Authorization": f"Bearer {token}"}
            )
            
            # Get contacts
            contacts_response = await client.get(
                f"{self.mcp_url}/mcp/get_contacts",
                params={"username": username},
                headers={"Authorization": f"Bearer {token}"}
            )
            
            balance_data = balance_response.json()
            transactions_data = transactions_response.json()
            contacts_data = contacts_response.json()
            
            return {
                "account_info": {
                    "account_id": account_id,
                    "username": username,
                    "balance": balance_data.get("balance", 0)
                },
                "recent_transactions": transactions_data.get("transactions", {}).get("transactions", [])[:5],
                "contacts": contacts_data.get("contacts", {}).get("contacts", [])
            }
            
        except Exception as e:
            logger.error(f"Error gathering account data: {e}")
            return {"account_info": {"account_id": account_id, "username": username}}
    
    def _classify_query(self, query: str) -> str:
        """Classify the type of customer query"""
        query_lower = query.lower()
        
        for category, keywords in self.support_knowledge_base.items():
            if any(keyword in query_lower for keyword in keywords.split(", ")):
                return category
        
        return "general"
    
    async def _generate_support_response(self, query: str, query_type: str, account_data: Dict[str, Any], context: Optional[Dict] = None) -> Dict[str, Any]:
        """Generate AI response using Gemini"""
        try:
            # Prepare context for AI
            account_info = account_data.get("account_info", {})
            recent_transactions = account_data.get("recent_transactions", [])
            
            prompt = f"""
            You are a helpful customer support AI agent for Bank of Anthos.
            
            Customer Query: "{query}"
            Query Type: {query_type}
            
            Account Context:
            - Account ID: {account_info.get('account_id', 'N/A')}
            - Username: {account_info.get('username', 'N/A')}
            - Current Balance: ${account_info.get('balance', 0)/100:.2f}
            - Recent Transactions: {len(recent_transactions)} transactions
            
            Provide a helpful, accurate, and friendly response. Include:
            1. Direct answer to their question
            2. Relevant account information if applicable
            3. Suggested actions they can take
            4. Confidence level in your response (0-1)
            5. Whether follow-up is needed
            
            Format as JSON:
            {{
                "response": "detailed helpful response",
                "confidence": 0.9,
                "suggested_actions": ["action1", "action2"],
                "follow_up_required": false
            }}
            """
            
            response = self.model.generate_content(prompt)
            
            try:
                ai_response = json.loads(response.text)
            except json.JSONDecodeError:
                # Fallback response
                ai_response = {
                    "response": f"I understand you're asking about {query_type}. Let me help you with that.",
                    "confidence": 0.7,
                    "suggested_actions": ["Check your account balance", "Review recent transactions"],
                    "follow_up_required": False
                }
            
            return ai_response
            
        except Exception as e:
            logger.error(f"Error generating support response: {e}")
            return {
                "response": "I'm here to help with your banking needs. Please let me know how I can assist you.",
                "confidence": 0.5,
                "suggested_actions": ["Contact customer service"],
                "follow_up_required": True
            }
    
    def _needs_escalation(self, query: str, confidence: float) -> bool:
        """Determine if the query needs human escalation"""
        escalation_keywords = [
            "fraud", "stolen", "hacked", "unauthorized", "dispute",
            "complaint", "lawsuit", "legal", "attorney", "lawyer"
        ]
        
        query_lower = query.lower()
        has_escalation_keywords = any(keyword in query_lower for keyword in escalation_keywords)
        
        return has_escalation_keywords or confidence < 0.6
    
    async def get_account_summary(self, client: httpx.AsyncClient, token: str, account_id: str) -> Dict[str, Any]:
        """Get account summary for support context"""
        try:
            account_data = await self._gather_account_data(client, token, account_id, "user")
            
            return {
                "summary": f"Account {account_id} with balance ${account_data.get('account_info', {}).get('balance', 0)/100:.2f}",
                "recent_activity": len(account_data.get('recent_transactions', [])),
                "contacts_count": len(account_data.get('contacts', [])),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting account summary: {e}")
            return {"error": str(e)}

# Initialize agent
customer_support = CustomerSupportAgent()

# HTTP client dependency
async def get_client():
    async with httpx.AsyncClient(timeout=30.0) as client:
        yield client

# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "agent": "customer-support", "timestamp": datetime.now().isoformat()}

@app.get("/version")
async def version():
    """Version endpoint"""
    return {"version": "1.0.0", "agent": "customer-support"}

@app.post("/support", response_model=SupportResponse)
async def handle_support_request(
    request: SupportRequest,
    client: httpx.AsyncClient = Depends(get_client)
):
    """Handle customer support request"""
    try:
        response = await customer_support.process_support_request(
            client, request.user_token, request.query, request.context
        )
        return response
        
    except Exception as e:
        logger.error(f"Error in support endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/summary/{account_id}")
async def get_account_summary(
    account_id: str,
    user_token: str,
    client: httpx.AsyncClient = Depends(get_client)
):
    """Get account summary for support"""
    try:
        summary = await customer_support.get_account_summary(client, user_token, account_id)
        return summary
        
    except Exception as e:
        logger.error(f"Error getting account summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/classify")
async def classify_query(query: str):
    """Classify customer query type"""
    try:
        query_type = customer_support._classify_query(query)
        return {
            "query": query,
            "type": query_type,
            "confidence": 0.8,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error classifying query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/knowledge-base")
async def get_knowledge_base():
    """Get support knowledge base categories"""
    return {
        "categories": customer_support.support_knowledge_base,
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)

