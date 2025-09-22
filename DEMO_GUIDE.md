# AI-Enhanced Bank of Anthos Demo Guide

## Overview

This guide demonstrates the AI-enhanced Bank of Anthos application for the GKE Turns 10 Hackathon. The demo showcases how AI agents enhance the existing banking microservices without modifying the core application code.

## Demo Scenarios

### 1. Financial Advisor Agent Demo

**Scenario**: User wants financial advice based on their transaction history

**Steps**:
1. Access Bank of Anthos frontend
2. Login with demo credentials
3. Navigate to "AI Financial Advisor" section
4. Ask: "How can I improve my spending habits?"
5. Observe AI-generated advice with:
   - Spending pattern analysis
   - Budget recommendations
   - Risk assessment
   - Personalized suggestions

**Expected Output**:
```json
{
  "advice": "Based on your transaction history, I recommend reducing dining out expenses by 20% to save approximately $150 monthly.",
  "confidence": 0.87,
  "insights": [
    "You spend 40% of your income on dining out",
    "Your largest expense category is entertainment",
    "You have consistent monthly income"
  ],
  "recommendations": [
    "Set up automatic savings transfers",
    "Create a monthly budget for dining out",
    "Consider investing excess funds"
  ],
  "risk_assessment": "low - healthy financial habits"
}
```

### 2. Fraud Detection Agent Demo

**Scenario**: Suspicious transaction detected

**Steps**:
1. Simulate a large transaction ($5000+)
2. Trigger fraud detection analysis
3. Observe real-time fraud assessment
4. Review risk scoring and reasons
5. Check fraud alerts dashboard

**Expected Output**:
```json
{
  "is_fraudulent": true,
  "risk_score": 0.85,
  "confidence": 0.92,
  "reasons": [
    "Transaction amount exceeds normal spending pattern",
    "Unusual timing (late night transaction)",
    "First-time transaction with new recipient"
  ],
  "recommendations": [
    "Contact customer immediately",
    "Temporarily freeze account",
    "Request additional verification"
  ],
  "anomaly_features": {
    "amount": 500000,
    "hour": 23,
    "day_of_week": 6
  }
}
```

### 3. Customer Support Agent Demo

**Scenario**: Customer needs help with account information

**Steps**:
1. Access customer support chat
2. Ask: "What's my current balance and recent transactions?"
3. Observe AI response with account summary
4. Ask follow-up: "Can you explain my last transaction?"
5. Test escalation detection

**Expected Output**:
```json
{
  "response": "Your current balance is $2,450.00. You have 5 recent transactions, with the last one being a $50.00 payment to 'Coffee Shop' yesterday.",
  "confidence": 0.95,
  "suggested_actions": [
    "View detailed transaction history",
    "Set up transaction alerts",
    "Download account statement"
  ],
  "account_info": {
    "account_id": "demo-account",
    "username": "demo-user",
    "balance": 245000
  },
  "escalation_needed": false,
  "follow_up_required": false
}
```

## Technical Demo Points

### 1. Non-Invasive Integration
- Show that Bank of Anthos core code is unchanged
- Demonstrate AI agents as separate containers
- Highlight MCP server as the integration layer

### 2. GKE Deployment
- Show Kubernetes pods running all services
- Demonstrate auto-scaling capabilities
- Display service mesh and load balancing

### 3. Google AI Integration
- Show Gemini API calls in logs
- Demonstrate real-time AI processing
- Highlight confidence scoring and reasoning

### 4. Monitoring and Observability
- Show health checks and metrics
- Display logs from all services
- Demonstrate error handling and recovery

## Demo Script

### Introduction (2 minutes)
"Welcome to the AI-Enhanced Bank of Anthos demonstration for the GKE Turns 10 Hackathon. This solution shows how to enhance existing microservices with AI agents without modifying the core application code."

### Architecture Overview (3 minutes)
"Let me show you the architecture:
- Original Bank of Anthos microservices remain unchanged
- New AI agents deployed as separate containers
- MCP server provides seamless API integration
- All running on Google Kubernetes Engine"

### Live Demo (10 minutes)
1. **Financial Advisor**: "Let's see how AI can provide personalized financial advice"
2. **Fraud Detection**: "Watch as AI detects suspicious transactions in real-time"
3. **Customer Support**: "Experience intelligent customer service powered by AI"

### Technical Deep Dive (5 minutes)
- Show Kubernetes deployment
- Demonstrate Google AI integration
- Highlight monitoring and observability

### Q&A (5 minutes)
Answer questions about:
- Implementation details
- Scalability considerations
- Security measures
- Cost optimization

## Demo Environment Setup

### Prerequisites
- GKE cluster running
- All services deployed and healthy
- Demo user accounts created
- Sample transaction data loaded

### Test Data
```sql
-- Sample transactions for demo
INSERT INTO transactions VALUES 
('txn1', 'demo-account', 'coffee-shop', -500, '2024-01-15T08:30:00Z'),
('txn2', 'demo-account', 'grocery-store', -2500, '2024-01-14T15:45:00Z'),
('txn3', 'demo-account', 'salary-deposit', 500000, '2024-01-01T09:00:00Z');
```

### Demo Credentials
- Username: `demo-user`
- Password: `demo-password`
- Account ID: `demo-account`

## Troubleshooting

### Common Issues
1. **AI Agent Not Responding**: Check Google AI API key
2. **MCP Server Errors**: Verify Bank of Anthos service URLs
3. **Authentication Failures**: Check JWT token validity
4. **Performance Issues**: Monitor resource usage and scaling

### Debug Commands
```bash
# Check pod status
kubectl get pods

# View logs
kubectl logs -f deployment/financial-advisor-agent

# Test AI agent endpoint
curl -X POST http://localhost:8080/advice \
  -H "Content-Type: application/json" \
  -d '{"user_token":"demo-token","account_id":"demo-account","query":"financial advice"}'
```

## Success Metrics

### Technical Metrics
- Response time < 2 seconds
- 99.9% uptime
- Successful AI processing rate > 95%
- Zero core application modifications

### Business Metrics
- Improved customer satisfaction
- Reduced fraud incidents
- Faster customer support resolution
- Enhanced financial insights

This demo showcases the power of GKE for hosting AI workloads while maintaining existing microservices architecture, perfectly aligning with the hackathon requirements.

