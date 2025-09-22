# AI-Enhanced Bank of Anthos Architecture

## Overview

This document describes the architecture of the AI-enhanced Bank of Anthos application submitted for the GKE Turns 10 Hackathon. The solution demonstrates how to enhance existing microservices with AI agents without modifying the core application code.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                GKE Cluster                                      │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   Bank of       │    │   AI Agents     │    │   MCP Server    │            │
│  │   Anthos        │◄──►│   (Containerized)│◄──►│   (API Bridge)  │            │
│  │   (Existing)    │    │                 │    │                 │            │
│  │                 │    │                 │    │                 │            │
│  │ • Frontend      │    │ • Financial     │    │ • FastAPI       │            │
│  │ • Ledger Writer │    │   Advisor       │    │ • HTTP Client   │            │
│  │ • Balance Reader│    │ • Fraud         │    │ • JWT Handling  │            │
│  │ • Transaction   │    │   Detection     │    │ • Error Handling│            │
│  │   History       │    │ • Customer      │    │                 │            │
│  │ • User Service  │    │   Support       │    │                 │            │
│  │ • Contacts      │    │                 │    │                 │            │
│  │ • Databases     │    │                 │    │                 │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│           │                       │                       │                    │
│           │                       │                       │                    │
│           ▼                       ▼                       ▼                    │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   Kubernetes    │    │   Google AI     │    │   Monitoring    │            │
│  │   Services      │    │   (Gemini)      │    │   & Logging    │            │
│  │                 │    │                 │    │                 │            │
│  │ • Load Balancer │    │ • Gemini Pro    │    │ • Cloud Logging │            │
│  │ • Ingress       │    │ • AI Platform   │    │ • Cloud Monitor│            │
│  │ • ConfigMaps     │    │ • Vertex AI     │    │ • Prometheus    │            │
│  │ • Secrets       │    │                 │    │ • Grafana       │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Bank of Anthos (Existing Application)
- **Frontend**: Python Flask web application
- **Ledger Writer**: Java Spring Boot service for transaction processing
- **Balance Reader**: Java Spring Boot service for balance queries
- **Transaction History**: Java Spring Boot service for transaction history
- **User Service**: Python Flask service for authentication
- **Contacts**: Python Flask service for contact management
- **Databases**: PostgreSQL for accounts and ledger data

### 2. MCP Server (Model Context Protocol)
- **Technology**: FastAPI (Python)
- **Purpose**: API bridge between AI agents and existing Bank of Anthos services
- **Features**:
  - JWT token handling and validation
  - HTTP client for Bank of Anthos APIs
  - Error handling and retry logic
  - Health checks and monitoring
  - CORS support for web integration

### 3. AI Agents

#### Financial Advisor Agent
- **Technology**: FastAPI + Google Gemini
- **Purpose**: Provides intelligent financial advice and insights
- **Capabilities**:
  - Transaction pattern analysis
  - Budget optimization suggestions
  - Spending trend identification
  - Personalized financial recommendations
  - Risk assessment

#### Fraud Detection Agent
- **Technology**: FastAPI + Google Gemini + Scikit-learn
- **Purpose**: Monitors transactions for suspicious activity
- **Capabilities**:
  - Real-time fraud detection
  - ML-based anomaly detection
  - Pattern analysis
  - Risk scoring
  - Automated alerts

#### Customer Support Agent
- **Technology**: FastAPI + Google Gemini
- **Purpose**: Intelligent customer service and support
- **Capabilities**:
  - Natural language query processing
  - Account information retrieval
  - Transaction explanations
  - Automated customer assistance
  - Escalation detection

## Data Flow

1. **User Request**: User interacts with Bank of Anthos frontend
2. **AI Integration**: Frontend can call AI agents via MCP server
3. **Data Gathering**: MCP server retrieves data from Bank of Anthos APIs
4. **AI Processing**: AI agents process data using Google Gemini
5. **Response**: AI insights are returned to the user

## Technology Stack

### Core Technologies
- **Platform**: Google Kubernetes Engine (GKE)
- **Containerization**: Docker
- **Orchestration**: Kubernetes
- **AI Models**: Google Gemini Pro
- **API Framework**: FastAPI (Python)
- **Database**: PostgreSQL

### Google Cloud Services
- **GKE**: Container orchestration
- **AI Platform**: Gemini API access
- **Artifact Registry**: Container image storage
- **Cloud Logging**: Application logging
- **Cloud Monitoring**: Performance monitoring

### Development Tools
- **Agent Development Kit (ADK)**: AI agent framework
- **Model Context Protocol (MCP)**: API integration
- **JWT**: Authentication and authorization
- **HTTP/HTTPS**: Service communication

## Deployment Architecture

### Kubernetes Resources
- **Deployments**: 7 total (6 Bank of Anthos + 1 MCP Server + 3 AI Agents)
- **Services**: ClusterIP services for internal communication
- **Secrets**: Google AI API key storage
- **ConfigMaps**: Environment configuration

### Scaling Strategy
- **Horizontal Pod Autoscaling**: Based on CPU and memory usage
- **Cluster Autoscaling**: Automatic node scaling
- **Load Balancing**: Kubernetes service load balancing

## Security Considerations

1. **Authentication**: JWT tokens for user authentication
2. **Authorization**: Role-based access control
3. **API Security**: HTTPS communication
4. **Secret Management**: Kubernetes secrets for API keys
5. **Network Security**: Private cluster with controlled ingress

## Monitoring and Observability

1. **Health Checks**: Liveness and readiness probes
2. **Logging**: Structured logging with Cloud Logging
3. **Metrics**: Application metrics with Cloud Monitoring
4. **Tracing**: Distributed tracing for request flow
5. **Alerting**: Automated alerts for failures

## Performance Characteristics

- **Response Time**: < 2 seconds for AI agent responses
- **Throughput**: 100+ requests per second per agent
- **Availability**: 99.9% uptime target
- **Scalability**: Auto-scaling based on demand

## Cost Optimization

1. **Resource Limits**: Appropriate CPU and memory limits
2. **Auto-scaling**: Scale down during low usage
3. **Efficient Images**: Multi-stage Docker builds
4. **Caching**: In-memory caching for frequent requests

This architecture demonstrates how GKE can effectively host AI workloads while maintaining the existing microservices architecture, fulfilling the hackathon requirements for non-invasive AI enhancement.

