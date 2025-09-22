# AI-Enhanced Bank of Anthos Architecture Diagram

## Mermaid Diagram

```mermaid
graph TB
    subgraph "GKE Cluster"
        subgraph "Bank of Anthos (Existing)"
            FE[Frontend<br/>Python Flask]
            LW[Ledger Writer<br/>Java Spring Boot]
            BR[Balance Reader<br/>Java Spring Boot]
            TH[Transaction History<br/>Java Spring Boot]
            US[User Service<br/>Python Flask]
            CT[Contacts<br/>Python Flask]
            DB1[(Accounts DB<br/>PostgreSQL)]
            DB2[(Ledger DB<br/>PostgreSQL)]
        end
        
        subgraph "AI Enhancement Layer"
            MCP[MCP Server<br/>FastAPI<br/>API Bridge]
            
            subgraph "AI Agents"
                FA[Financial Advisor<br/>Gemini AI]
                FD[Fraud Detection<br/>Gemini + ML]
                CS[Customer Support<br/>Gemini AI]
            end
        end
        
        subgraph "Google Cloud Services"
            GAI[Google AI<br/>Gemini API]
            GKE[GKE<br/>Kubernetes]
            AR[Artifact Registry<br/>Container Images]
            CL[Cloud Logging<br/>Monitoring]
        end
    end
    
    subgraph "External"
        USER[Bank Customers]
        DEV[Developers]
    end
    
    %% User interactions
    USER --> FE
    DEV --> GKE
    
    %% Bank of Anthos internal connections
    FE --> LW
    FE --> BR
    FE --> TH
    FE --> US
    FE --> CT
    LW --> DB2
    BR --> DB2
    TH --> DB2
    US --> DB1
    CT --> DB1
    
    %% AI integration
    FE --> MCP
    MCP --> LW
    MCP --> BR
    MCP --> TH
    MCP --> US
    MCP --> CT
    
    %% AI agents
    MCP --> FA
    MCP --> FD
    MCP --> CS
    
    %% Google AI integration
    FA --> GAI
    FD --> GAI
    CS --> GAI
    
    %% GKE services
    GKE --> AR
    GKE --> CL
    
    %% Styling
    classDef existing fill:#e1f5fe
    classDef ai fill:#f3e5f5
    classDef gcp fill:#e8f5e8
    classDef external fill:#fff3e0
    
    class FE,LW,BR,TH,US,CT,DB1,DB2 existing
    class MCP,FA,FD,CS ai
    class GAI,GKE,AR,CL gcp
    class USER,DEV external
```

## Architecture Components

### Bank of Anthos (Existing - Unmodified)
- **Frontend**: Python Flask web application
- **Ledger Writer**: Java Spring Boot transaction processing
- **Balance Reader**: Java Spring Boot balance queries
- **Transaction History**: Java Spring Boot transaction history
- **User Service**: Python Flask authentication
- **Contacts**: Python Flask contact management
- **Databases**: PostgreSQL for accounts and ledger

### AI Enhancement Layer
- **MCP Server**: FastAPI-based API bridge
- **Financial Advisor Agent**: Gemini-powered financial insights
- **Fraud Detection Agent**: ML + Gemini fraud monitoring
- **Customer Support Agent**: Gemini-powered customer service

### Google Cloud Services
- **Google AI**: Gemini API for AI processing
- **GKE**: Kubernetes orchestration platform
- **Artifact Registry**: Container image storage
- **Cloud Logging**: Application monitoring

## Data Flow

1. **User Request**: Customer interacts with Bank of Anthos frontend
2. **AI Integration**: Frontend calls AI agents via MCP server
3. **Data Retrieval**: MCP server fetches data from Bank of Anthos APIs
4. **AI Processing**: AI agents process data using Google Gemini
5. **Response**: AI insights returned to user through frontend

## Key Benefits

- **Non-Invasive**: Core Bank of Anthos code unchanged
- **Scalable**: GKE auto-scaling for AI workloads
- **Intelligent**: Google Gemini powers all AI capabilities
- **Production-Ready**: Full monitoring and observability
- **Secure**: JWT authentication and secret management

