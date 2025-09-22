#!/usr/bin/env python3
"""
Financial Advisor AI Agent for Bank of Anthos
Provides intelligent financial advice and insights using Google Gemini
"""

import asyncio
import json
import logging
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import httpx
import google.generativeai as genai
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Financial Advisor Agent", version="1.0.0")

# Configuration
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://mcp-server:8080")
GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")

# Initialize Google AI
genai.configure(api_key=GOOGLE_AI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Pydantic models
class FinancialAdviceRequest(BaseModel):
    user_token: str
    account_id: str
    query: str
    context: Optional[Dict[str, Any]] = None

class FinancialAdviceResponse(BaseModel):
    advice: str
    confidence: float
    insights: List[str]
    recommendations: List[str]
    risk_assessment: str
    data_analysis: Dict[str, Any]

class FinancialAdvisorAgent:
    """Financial Advisor AI Agent using Google Gemini"""
    
    def __init__(self):
        self.model = model
        self.mcp_url = MCP_SERVER_URL
    
    async def analyze_financial_data(self, client: httpx.AsyncClient, token: str, account_id: str) -> Dict[str, Any]:
        """Analyze user's financial data"""
        try:
            # Get balance and transaction history
            balance_response = await client.get(
                f"{self.mcp_url}/mcp/get_balance",
                params={"account_id": account_id},
                headers={"Authorization": f"Bearer {token}"}
            )
            
            transactions_response = await client.get(
                f"{self.mcp_url}/mcp/get_transactions",
                params={"account_id": account_id},
                headers={"Authorization": f"Bearer {token}"}
            )
            
            balance_data = balance_response.json()
            transactions_data = transactions_response.json()
            
            return {
                "balance": balance_data,
                "transactions": transactions_data,
                "analysis_timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error analyzing financial data: {e}")
            return {"error": str(e)}
    
    async def generate_financial_advice(self, financial_data: Dict[str, Any], query: str) -> FinancialAdviceResponse:
        """Generate financial advice using Gemini AI"""
        try:
            # Prepare context for AI
            balance = financial_data.get("balance", {}).get("balance", 0)
            transactions = financial_data.get("transactions", {}).get("transactions", [])
            
            # Analyze transaction patterns
            spending_patterns = self._analyze_spending_patterns(transactions)
            budget_analysis = self._analyze_budget(transactions, balance)
            
            # Create comprehensive prompt for Gemini
            prompt = f"""
            You are an expert financial advisor AI agent for Bank of Anthos.
            
            User Query: {query}
            
            Financial Data:
            - Current Balance: ${balance/100:.2f}
            - Recent Transactions: {len(transactions)} transactions
            - Spending Patterns: {spending_patterns}
            - Budget Analysis: {budget_analysis}
            
            Please provide:
            1. Personalized financial advice based on the query
            2. Key insights about their financial behavior
            3. Specific recommendations for improvement
            4. Risk assessment of their current financial situation
            5. Confidence level in your analysis (0-1)
            
            Format your response as JSON with the following structure:
            {{
                "advice": "detailed advice text",
                "insights": ["insight1", "insight2", "insight3"],
                "recommendations": ["rec1", "rec2", "rec3"],
                "risk_assessment": "low/medium/high with explanation",
                "confidence": 0.85
            }}
            """
            
            response = self.model.generate_content(prompt)
            
            # Parse AI response
            try:
                ai_response = json.loads(response.text)
            except json.JSONDecodeError:
                # Fallback if response isn't valid JSON
                ai_response = {
                    "advice": response.text,
                    "insights": ["AI analysis completed"],
                    "recommendations": ["Review your spending patterns"],
                    "risk_assessment": "medium - requires further analysis",
                    "confidence": 0.7
                }
            
            return FinancialAdviceResponse(
                advice=ai_response.get("advice", "Financial analysis completed"),
                confidence=ai_response.get("confidence", 0.7),
                insights=ai_response.get("insights", []),
                recommendations=ai_response.get("recommendations", []),
                risk_assessment=ai_response.get("risk_assessment", "medium"),
                data_analysis={
                    "spending_patterns": spending_patterns,
                    "budget_analysis": budget_analysis,
                    "transaction_count": len(transactions),
                    "current_balance": balance
                }
            )
            
        except Exception as e:
            logger.error(f"Error generating financial advice: {e}")
            raise HTTPException(status_code=500, detail=f"AI analysis failed: {str(e)}")
    
    def _analyze_spending_patterns(self, transactions: List[Dict]) -> Dict[str, Any]:
        """Analyze spending patterns from transactions"""
        if not transactions:
            return {"total_spending": 0, "categories": {}, "trend": "no_data"}
        
        total_spending = 0
        categories = {}
        recent_dates = []
        
        for transaction in transactions:
            amount = transaction.get("amount", 0)
            if amount < 0:  # Outgoing transactions
                total_spending += abs(amount)
                # Simple categorization based on amount ranges
                if amount < -50000:  # > $500
                    category = "large_purchases"
                elif amount < -10000:  # $100-$500
                    category = "medium_purchases"
                else:
                    category = "small_purchases"
                
                categories[category] = categories.get(category, 0) + abs(amount)
                recent_dates.append(transaction.get("timestamp", ""))
        
        # Calculate trend (simplified)
        trend = "stable"
        if len(recent_dates) > 1:
            trend = "increasing" if total_spending > 100000 else "stable"
        
        return {
            "total_spending": total_spending,
            "categories": categories,
            "trend": trend,
            "transaction_count": len(transactions)
        }
    
    def _analyze_budget(self, transactions: List[Dict], balance: int) -> Dict[str, Any]:
        """Analyze budget based on transactions and balance"""
        spending_patterns = self._analyze_spending_patterns(transactions)
        monthly_spending = spending_patterns.get("total_spending", 0)
        
        # Simple budget analysis
        if balance > 500000:  # > $5000
            budget_status = "healthy"
        elif balance > 100000:  # > $1000
            budget_status = "moderate"
        else:
            budget_status = "tight"
        
        return {
            "budget_status": budget_status,
            "monthly_spending": monthly_spending,
            "balance_to_spending_ratio": balance / max(monthly_spending, 1),
            "recommendation": self._get_budget_recommendation(budget_status, balance)
        }
    
    def _get_budget_recommendation(self, status: str, balance: int) -> str:
        """Get budget recommendation based on status"""
        if status == "healthy":
            return "Consider investing excess funds"
        elif status == "moderate":
            return "Monitor spending and build emergency fund"
        else:
            return "Reduce expenses and increase income"

# Initialize agent
financial_advisor = FinancialAdvisorAgent()

# HTTP client dependency
async def get_client():
    async with httpx.AsyncClient(timeout=30.0) as client:
        yield client

# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "agent": "financial-advisor", "timestamp": datetime.now().isoformat()}

@app.get("/version")
async def version():
    """Version endpoint"""
    return {"version": "1.0.0", "agent": "financial-advisor"}

@app.post("/advice", response_model=FinancialAdviceResponse)
async def get_financial_advice(
    request: FinancialAdviceRequest,
    client: httpx.AsyncClient = Depends(get_client)
):
    """Get personalized financial advice"""
    try:
        # Analyze financial data
        financial_data = await financial_advisor.analyze_financial_data(
            client, request.user_token, request.account_id
        )
        
        if "error" in financial_data:
            raise HTTPException(status_code=400, detail=financial_data["error"])
        
        # Generate AI advice
        advice_response = await financial_advisor.generate_financial_advice(
            financial_data, request.query
        )
        
        return advice_response
        
    except Exception as e:
        logger.error(f"Error in financial advice endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/insights/{account_id}")
async def get_financial_insights(
    account_id: str,
    user_token: str,
    client: httpx.AsyncClient = Depends(get_client)
):
    """Get general financial insights"""
    try:
        financial_data = await financial_advisor.analyze_financial_data(
            client, user_token, account_id
        )
        
        if "error" in financial_data:
            raise HTTPException(status_code=400, detail=financial_data["error"])
        
        spending_patterns = financial_advisor._analyze_spending_patterns(
            financial_data.get("transactions", {}).get("transactions", [])
        )
        
        budget_analysis = financial_advisor._analyze_budget(
            financial_data.get("transactions", {}).get("transactions", []),
            financial_data.get("balance", {}).get("balance", 0)
        )
        
        return {
            "spending_patterns": spending_patterns,
            "budget_analysis": budget_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting insights: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)

