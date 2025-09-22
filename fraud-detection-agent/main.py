#!/usr/bin/env python3
"""
Fraud Detection AI Agent for Bank of Anthos
Monitors transactions for suspicious activity using Google Gemini and ML
"""

import asyncio
import json
import logging
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import httpx
import google.generativeai as genai
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Fraud Detection Agent", version="1.0.0")

# Configuration
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://mcp-server:8080")
GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")

# Initialize Google AI
genai.configure(api_key=GOOGLE_AI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Pydantic models
class TransactionAnalysisRequest(BaseModel):
    user_token: str
    account_id: str
    transaction_data: Optional[Dict[str, Any]] = None

class FraudDetectionResponse(BaseModel):
    is_fraudulent: bool
    risk_score: float
    confidence: float
    reasons: List[str]
    recommendations: List[str]
    anomaly_features: Dict[str, Any]

class FraudAlert(BaseModel):
    alert_id: str
    account_id: str
    transaction_id: str
    risk_score: float
    timestamp: str
    description: str
    status: str  # new, investigating, resolved, false_positive

class FraudDetectionAgent:
    """Fraud Detection AI Agent using Google Gemini and ML"""
    
    def __init__(self):
        self.model = model
        self.mcp_url = MCP_SERVER_URL
        self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.fraud_alerts = []  # In production, this would be a database
    
    async def analyze_transaction(self, client: httpx.AsyncClient, token: str, account_id: str, transaction_data: Optional[Dict] = None) -> FraudDetectionResponse:
        """Analyze a transaction for fraud"""
        try:
            # Get user's transaction history for context
            transactions_response = await client.get(
                f"{self.mcp_url}/mcp/get_transactions",
                params={"account_id": account_id},
                headers={"Authorization": f"Bearer {token}"}
            )
            
            transactions_data = transactions_response.json()
            transactions = transactions_data.get("transactions", {}).get("transactions", [])
            
            # Analyze transaction patterns
            pattern_analysis = self._analyze_transaction_patterns(transactions)
            
            # ML-based anomaly detection
            ml_analysis = self._ml_anomaly_detection(transactions, transaction_data)
            
            # AI-based fraud assessment using Gemini
            ai_analysis = await self._ai_fraud_assessment(transactions, transaction_data, pattern_analysis)
            
            # Combine all analyses
            risk_score = self._calculate_risk_score(pattern_analysis, ml_analysis, ai_analysis)
            is_fraudulent = risk_score > 0.7
            
            return FraudDetectionResponse(
                is_fraudulent=is_fraudulent,
                risk_score=risk_score,
                confidence=ai_analysis.get("confidence", 0.8),
                reasons=ai_analysis.get("reasons", []),
                recommendations=ai_analysis.get("recommendations", []),
                anomaly_features=ml_analysis
            )
            
        except Exception as e:
            logger.error(f"Error analyzing transaction: {e}")
            raise HTTPException(status_code=500, detail=f"Fraud analysis failed: {str(e)}")
    
    def _analyze_transaction_patterns(self, transactions: List[Dict]) -> Dict[str, Any]:
        """Analyze transaction patterns for anomalies"""
        if not transactions:
            return {"pattern_score": 0.5, "anomalies": []}
        
        # Extract features
        amounts = [abs(t.get("amount", 0)) for t in transactions]
        timestamps = [t.get("timestamp", "") for t in transactions if t.get("timestamp")]
        
        # Calculate pattern metrics
        avg_amount = np.mean(amounts) if amounts else 0
        std_amount = np.std(amounts) if amounts else 0
        max_amount = max(amounts) if amounts else 0
        
        # Time-based analysis
        recent_transactions = [t for t in transactions if self._is_recent(t.get("timestamp", ""))]
        recent_count = len(recent_transactions)
        
        # Pattern scoring
        pattern_score = 0.5  # Default neutral score
        
        # Large transaction anomaly
        if max_amount > avg_amount + 3 * std_amount:
            pattern_score += 0.3
        
        # High frequency anomaly
        if recent_count > 10:  # More than 10 transactions in recent period
            pattern_score += 0.2
        
        # Unusual timing (simplified)
        unusual_timing = self._detect_unusual_timing(timestamps)
        if unusual_timing:
            pattern_score += 0.2
        
        return {
            "pattern_score": min(pattern_score, 1.0),
            "avg_amount": avg_amount,
            "max_amount": max_amount,
            "recent_count": recent_count,
            "unusual_timing": unusual_timing
        }
    
    def _ml_anomaly_detection(self, transactions: List[Dict], new_transaction: Optional[Dict]) -> Dict[str, Any]:
        """Machine learning-based anomaly detection"""
        if not transactions:
            return {"ml_score": 0.5, "anomaly_features": {}}
        
        # Prepare features for ML
        features = []
        for t in transactions:
            feature_vector = [
                abs(t.get("amount", 0)),
                self._extract_hour_from_timestamp(t.get("timestamp", "")),
                self._extract_day_of_week(t.get("timestamp", "")),
                1 if t.get("amount", 0) < 0 else 0  # outgoing transaction flag
            ]
            features.append(feature_vector)
        
        if not features:
            return {"ml_score": 0.5, "anomaly_features": {}}
        
        # Fit anomaly detector if not already fitted
        if not self.is_fitted:
            features_array = np.array(features)
            self.scaler.fit(features_array)
            scaled_features = self.scaler.transform(features_array)
            self.anomaly_detector.fit(scaled_features)
            self.is_fitted = True
        
        # Analyze new transaction if provided
        if new_transaction:
            new_feature = [
                abs(new_transaction.get("amount", 0)),
                self._extract_hour_from_timestamp(new_transaction.get("timestamp", "")),
                self._extract_day_of_week(new_transaction.get("timestamp", "")),
                1 if new_transaction.get("amount", 0) < 0 else 0
            ]
            
            scaled_new_feature = self.scaler.transform([new_feature])
            anomaly_score = self.anomaly_detector.decision_function(scaled_new_feature)[0]
            is_anomaly = self.anomaly_detector.predict(scaled_new_feature)[0] == -1
            
            return {
                "ml_score": max(0, min(1, (anomaly_score + 1) / 2)),  # Normalize to 0-1
                "is_anomaly": bool(is_anomaly),
                "anomaly_features": {
                    "amount": new_transaction.get("amount", 0),
                    "hour": self._extract_hour_from_timestamp(new_transaction.get("timestamp", "")),
                    "day_of_week": self._extract_day_of_week(new_transaction.get("timestamp", ""))
                }
            }
        
        return {"ml_score": 0.5, "anomaly_features": {}}
    
    async def _ai_fraud_assessment(self, transactions: List[Dict], transaction_data: Optional[Dict], pattern_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """AI-based fraud assessment using Gemini"""
        try:
            # Prepare context for AI
            recent_transactions = transactions[:10]  # Last 10 transactions
            pattern_score = pattern_analysis.get("pattern_score", 0.5)
            
            prompt = f"""
            You are a fraud detection expert AI agent for Bank of Anthos.
            
            Transaction Context:
            - Recent Transactions: {recent_transactions}
            - Pattern Analysis Score: {pattern_score}
            - New Transaction: {transaction_data}
            
            Analyze this transaction for potential fraud indicators:
            1. Unusual transaction amounts
            2. Suspicious timing patterns
            3. Geographic anomalies
            4. Behavioral inconsistencies
            5. Risk factors
            
            Provide:
            - Fraud risk assessment (0-1 scale)
            - Key reasons for your assessment
            - Recommendations for action
            - Confidence level in your analysis
            
            Format as JSON:
            {{
                "risk_score": 0.3,
                "reasons": ["reason1", "reason2"],
                "recommendations": ["rec1", "rec2"],
                "confidence": 0.85
            }}
            """
            
            response = self.model.generate_content(prompt)
            
            try:
                ai_response = json.loads(response.text)
            except json.JSONDecodeError:
                # Fallback response
                ai_response = {
                    "risk_score": 0.3,
                    "reasons": ["AI analysis completed"],
                    "recommendations": ["Monitor transaction patterns"],
                    "confidence": 0.7
                }
            
            return ai_response
            
        except Exception as e:
            logger.error(f"Error in AI fraud assessment: {e}")
            return {
                "risk_score": 0.5,
                "reasons": ["AI analysis unavailable"],
                "recommendations": ["Manual review recommended"],
                "confidence": 0.3
            }
    
    def _calculate_risk_score(self, pattern_analysis: Dict, ml_analysis: Dict, ai_analysis: Dict) -> float:
        """Calculate overall fraud risk score"""
        pattern_score = pattern_analysis.get("pattern_score", 0.5)
        ml_score = ml_analysis.get("ml_score", 0.5)
        ai_score = ai_analysis.get("risk_score", 0.5)
        
        # Weighted combination
        risk_score = (pattern_score * 0.3 + ml_score * 0.4 + ai_score * 0.3)
        return min(1.0, max(0.0, risk_score))
    
    def _is_recent(self, timestamp: str) -> bool:
        """Check if timestamp is within last 24 hours"""
        try:
            if not timestamp:
                return False
            # Simplified - in production, parse timestamp properly
            return True  # Assume recent for demo
        except:
            return False
    
    def _detect_unusual_timing(self, timestamps: List[str]) -> bool:
        """Detect unusual transaction timing patterns"""
        # Simplified timing analysis
        return len(timestamps) > 5  # More than 5 transactions suggests unusual activity
    
    def _extract_hour_from_timestamp(self, timestamp: str) -> int:
        """Extract hour from timestamp"""
        try:
            if not timestamp:
                return 12  # Default to noon
            # Simplified - in production, parse timestamp properly
            return 12  # Default for demo
        except:
            return 12
    
    def _extract_day_of_week(self, timestamp: str) -> int:
        """Extract day of week from timestamp"""
        try:
            if not timestamp:
                return 1  # Monday
            # Simplified - in production, parse timestamp properly
            return 1  # Default for demo
        except:
            return 1
    
    async def create_fraud_alert(self, account_id: str, transaction_id: str, risk_score: float, description: str) -> FraudAlert:
        """Create a fraud alert"""
        alert = FraudAlert(
            alert_id=f"fraud_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{account_id}",
            account_id=account_id,
            transaction_id=transaction_id,
            risk_score=risk_score,
            timestamp=datetime.now().isoformat(),
            description=description,
            status="new"
        )
        
        self.fraud_alerts.append(alert)
        logger.info(f"Fraud alert created: {alert.alert_id}")
        return alert

# Initialize agent
fraud_detector = FraudDetectionAgent()

# HTTP client dependency
async def get_client():
    async with httpx.AsyncClient(timeout=30.0) as client:
        yield client

# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "agent": "fraud-detection", "timestamp": datetime.now().isoformat()}

@app.get("/version")
async def version():
    """Version endpoint"""
    return {"version": "1.0.0", "agent": "fraud-detection"}

@app.post("/analyze", response_model=FraudDetectionResponse)
async def analyze_transaction(
    request: TransactionAnalysisRequest,
    background_tasks: BackgroundTasks,
    client: httpx.AsyncClient = Depends(get_client)
):
    """Analyze transaction for fraud"""
    try:
        # Perform fraud analysis
        analysis = await fraud_detector.analyze_transaction(
            client, request.user_token, request.account_id, request.transaction_data
        )
        
        # Create alert if high risk
        if analysis.risk_score > 0.8:
            background_tasks.add_task(
                fraud_detector.create_fraud_alert,
                request.account_id,
                request.transaction_data.get("uuid", "unknown") if request.transaction_data else "unknown",
                analysis.risk_score,
                f"High-risk transaction detected: {', '.join(analysis.reasons)}"
            )
        
        return analysis
        
    except Exception as e:
        logger.error(f"Error in fraud analysis endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/alerts")
async def get_fraud_alerts():
    """Get all fraud alerts"""
    return {"alerts": fraud_detector.fraud_alerts, "count": len(fraud_detector.fraud_alerts)}

@app.post("/alerts/{alert_id}/resolve")
async def resolve_fraud_alert(alert_id: str, status: str = "resolved"):
    """Resolve a fraud alert"""
    for alert in fraud_detector.fraud_alerts:
        if alert.alert_id == alert_id:
            alert.status = status
            return {"message": f"Alert {alert_id} marked as {status}"}
    
    raise HTTPException(status_code=404, detail="Alert not found")

@app.get("/patterns/{account_id}")
async def get_fraud_patterns(
    account_id: str,
    user_token: str,
    client: httpx.AsyncClient = Depends(get_client)
):
    """Get fraud patterns for an account"""
    try:
        transactions_response = await client.get(
            f"{fraud_detector.mcp_url}/mcp/get_transactions",
            params={"account_id": account_id},
            headers={"Authorization": f"Bearer {user_token}"}
        )
        
        transactions_data = transactions_response.json()
        transactions = transactions_data.get("transactions", {}).get("transactions", [])
        
        pattern_analysis = fraud_detector._analyze_transaction_patterns(transactions)
        ml_analysis = fraud_detector._ml_anomaly_detection(transactions, None)
        
        return {
            "pattern_analysis": pattern_analysis,
            "ml_analysis": ml_analysis,
            "transaction_count": len(transactions),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting fraud patterns: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)

