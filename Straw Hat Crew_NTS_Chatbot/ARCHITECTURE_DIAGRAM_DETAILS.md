# NTS - Agentic AI Support Platform
## Architectural Diagram Details (MVP)

---

## 1. SYSTEM OVERVIEW

**Platform Name**: Agentic AI Support Platform (Non-Technical Support)

**Purpose**: Enterprise-grade conversational AI system that automatically classifies users, detects intents, routes requests to specialized agents, and escalates issues to human support when needed.

**Core Principle**: Modular, policy-driven multi-agent architecture with transparency, explainability, and hallucination guards.

---

## 2. ARCHITECTURAL LAYERS

### Layer 1: Entry Point & CLI
```
┌─────────────────────────────────────┐
│   main.py (CLI/Interactive Mode)    │
│  - Demo mode execution              │
│  - Interactive commands             │
│  - Platform initialization          │
└─────────────────────────────────────┘
```

### Layer 2: Router & Orchestration
```
┌──────────────────────────────────────────────────────────────┐
│          SUPERVISOR AGENT                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ - Intent Detection (keyword-based heuristics)        │   │
│  │ - Persona Detection (end_user/business_user/admin)   │   │
│  │ - RBAC Policy Enforcement                            │   │
│  │ - Handoff Escalation Detection                       │   │
│  │ - Analytics & Audit Logging                          │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

### Layer 3: Specialized Agents
```
┌────────────────────┐  ┌──────────────────────┐  ┌────────────────┐
│  SUPPORT AGENT     │  │  TRIAGE AGENT        │  │ APPLICATION    │
│                    │  │                      │  │ GUIDANCE AGENT │
│ - Q&A             │  │ - Issue              │  │                │
│ - Progressive     │  │   Classification     │  │ - Progressive  │
│   Forms           │  │ - Auto Priority      │  │   Form Filling │
│ - User Intent     │  │   Detection          │  │ - Step          │
│   Clarification   │  │ - Ticket Payload     │  │   Tracking     │
└────────────────────┘  │   Generation         │  └────────────────┘
                        │ - SLA Estimation     │
                        └──────────────────────┘

┌────────────────────┐  ┌──────────────────────┐  ┌────────────────┐
│  BUSINESS DOCS     │  │  HANDOFF AGENT       │  │ FEEDBACK       │
│  AGENT             │  │                      │  │ SERVICE        │
│                    │  │ - Escalation Check   │  │                │
│ - Documentation   │  │ - Session Context    │  │ - Collect User │
│   Retrieval       │  │   Packaging          │  │   Feedback     │
│ - Confluence RAG  │  │ - Human Support      │  │ - Analytics    │
│ - Version         │  │   Routing            │  │                │
│   Comparison      │  │                      │  │                │
└────────────────────┘  └──────────────────────┘  └────────────────┘
```

### Layer 4: Core Services & Infrastructure
```
┌──────────────────────────────────────────────────────────────┐
│                    CORE MODULES                              │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │ Memory Module  │  │ Intent       │  │ Persona          │ │
│  │                │  │ Detection    │  │ Classifier       │ │
│  │ - In-Memory    │  │ - Keyword    │  │ - First 1-2 msgs │ │
│  │   (default)    │  │   Matching   │  │ - Heuristic      │ │
│  │ - Redis        │  │ - Confidence │  │   Scoring        │ │
│  │   (optional)   │  │   Scoring    │  │                  │ │
│  └────────────────┘  └──────────────┘  └──────────────────┘ │
│                                                               │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │ RBAC           │  │ Analytics    │  │ Audit Logging    │ │
│  │                │  │ Engine       │  │                  │ │
│  │ - Permissions  │  │ - Metrics    │  │ - Event Tracking │ │
│  │   Check        │  │ - Drop-off   │  │ - Secure Record  │ │
│  │ - Access       │  │   Points     │  │   Keeping        │ │
│  │   Control      │  │              │  │                  │ │
│  └────────────────┘  └──────────────┘  └──────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

### Layer 5: Data & Integration Services
```
┌────────────────────────┐  ┌──────────────────────┐
│ CONFLUENCE RAG         │  │ TICKETING SERVICE    │
│ (Knowledge Retrieval)  │  │                      │
│                        │  │ ┌────────────────┐   │
│ - Document Fetching    │  │ │ ServiceNow     │   │
│ - TF-IDF Re-ranking    │  │ │ Adapter        │   │
│ - Context Building     │  │ └────────────────┘   │
│ - Summarization*       │  │ ┌────────────────┐   │
│ - Version Comparison   │  │ │ Jira Adapter   │   │
└────────────────────────┘  │ └────────────────┘   │
                            │ - Dry-run Mode      │
┌────────────────────────┐  │ - Priority Mapping  │
│ SPECIALIZED SERVICES   │  │ - Payload Creation  │
│                        │  └──────────────────────┘
│ - Checklist Generator  │
│ - Data Structurer      │  ┌──────────────────────┐
│   (JSON/YAML/Table)    │  │ AZURE FOUNDRY*       │
│ - Ticket Analyzer      │  │                      │
└────────────────────────┘  │ - Summarization      │
                            │ - Clarifying Qs      │
                            │ - Explanations       │
                            │ - Graceful Fallback  │
                            └──────────────────────┘
* Optional integrations (fallback to heuristics)
```

### Layer 6: Observability & Monitoring
```
┌────────────────────────┐  ┌──────────────────────┐
│ PROMETHEUS METRICS     │  │ TELEMETRY MODULE     │
│                        │  │                      │
│ - HTTP Server Port     │  │ - Metrics Tracking   │
│   8000                 │  │ - Custom Events      │
│ - Metrics Endpoint     │  │                      │
└────────────────────────┘  └──────────────────────┘
```

---

## 3. DATA FLOW DIAGRAM (MVP)

```
USER INPUT
    │
    ▼
┌─────────────────────────────────┐
│ SUPERVISOR AGENT                │
│ ├─ Parse Message                │
│ ├─ Detect Persona               │
│ │  (Cache for session)          │
│ └─ Check RBAC Permissions       │
└──────────┬──────────────────────┘
           │
           ▼
      ┌────────────────────┐
      │ Intent Detection   │
      │ (Keyword Matching) │
      └────┬───────────────┘
           │
    ┌──────┴──────┬───────────┬─────────┐
    │             │           │         │
    ▼             ▼           ▼         ▼
┌──────────┐  ┌────────┐  ┌──────┐  ┌────────┐
│SUPPORT   │  │TRIAGE  │  │DOCS  │  │APP     │
│AGENT     │  │AGENT   │  │AGENT │  │GUIDANCE│
└──────────┘  └────────┘  └──────┘  └────────┘
    │             │           │         │
    └──────┬──────┴───────────┴─────────┘
           │
           ▼
    ┌──────────────────────┐
    │ Confidence Check      │
    │ (Low = Ask clarify)   │
    └──────┬───────────────┘
           │
      ┌────┴────┐
      │          │
      ▼          ▼
   ┌────┐    ┌─────────────────┐
   │HIGH│    │ Clarifying Q    │
   │    │    │ (from Azure or  │
   └────┘    │  heuristics)    │
             └─────────────────┘
             
   ┌────┐
   │    │
   ▼
┌──────────────────────────┐
│ Handoff Escalation Check │
└──────┬───────────────────┘
       │
   ┌───┴────┐
   │         │
   ▼         ▼
┌──────┐  ┌──────────────┐
│ROUTE │  │ESCALATE TO   │
│TO    │  │HUMAN SUPPORT │
│AGENT │  │(with context)│
└──────┘  └──────────────┘
   │           │
   └─────┬─────┘
         │
         ▼
┌──────────────────────────┐
│ Ticketing Service        │
│ (if issue/triage)        │
│ - Auto Priority          │
│ - Ticket Creation        │
│ - Notification           │
└──────────────────────────┘
   │
   ▼
┌──────────────────────────┐
│ Analytics & Audit Log    │
│ - Record Event           │
│ - Track Metrics          │
│ - Store Decision         │
└──────────────────────────┘
   │
   ▼
┌──────────────────────────┐
│ RESPONSE TO USER         │
│ + Explainability         │
│ + Feedback Collection    │
└──────────────────────────┘
```

---

## 4. KEY COMPONENTS - DETAILED VIEW

### 4.1 AGENTS (agents/)

| Agent | Purpose | Key Features |
|-------|---------|--------------|
| **Supervisor Agent** | Orchestrates all routing | Persona detection, RBAC, intent routing, handoff detection, analytics tracking |
| **Support Agent** | General Q&A & support | Memory integration, clarifying questions, progressive form filling |
| **Triage Agent** | Issue classification | Priority prediction, team routing, SLA estimation, ticket payload generation |
| **Application Guidance Agent** | Form-based guidance | Progressive forms, step tracking, validation, structured data collection |
| **Business Docs Agent** | Documentation retrieval | Confluence RAG, document summarization, version comparison, RBAC-aware access |
| **Handoff Agent** | Human escalation | Escalation detection, context packaging, session management, support tier routing |

### 4.2 CORE MODULES (core/)

| Module | Purpose | Responsibility |
|--------|---------|-----------------|
| **Memory** | Conversation persistence | Store/retrieve conversation history per session |
| **Memory Redis** | Distributed memory | Optional Redis backend for multi-instance deployments |
| **Intent Detection** | Intent classification | Keyword-based heuristic matching with confidence scoring |
| **Persona Classifier** | User type detection | Classify user as end_user, business_user, or admin |
| **RBAC Manager** | Access control | Permission checking, role-based feature gating |
| **Analytics Engine** | Metrics & insights | Track intents, drop-off points, patterns, conversation metrics |
| **Audit Logger** | Event tracking | Secure logging of decisions, escalations, policy violations |
| **Config Loader** | Configuration mgmt | Load environment-based settings |
| **Telemetry** | Prometheus metrics | Expose metrics for monitoring |

### 4.3 SERVICES (services/)

| Service | Purpose | Key Features |
|---------|---------|--------------|
| **Confluence RAG** | Knowledge retrieval | Document fetching, TF-IDF re-ranking, context building, optional summarization |
| **Ticketing Service** | Ticket management | ServiceNow/Jira adapters, dry-run mode, payload validation |
| **Ticket Analyzer** | Priority detection | Keyword-based scoring, severity estimation, team assignment |
| **Checklist Generator** | Dynamic checklists | Generate task checklists for different use cases |
| **Data Structurer** | Export structured data | JSON/YAML/Table exports of collected information |
| **Feedback Service** | User feedback | Collect ratings, patterns, satisfaction metrics |
| **Azure Foundry Client** | LLM Integration | Optional AI model for summarization, clarifying Qs (with graceful fallback) |
| **Snow/Jira Adapters** | Ticketing integration | API wrappers for ServiceNow and Jira |
| **Confluence Client** | Knowledge API | Client for Confluence document retrieval |

### 4.4 OBSERVABILITY (observability/)

| Module | Purpose |
|--------|---------|
| **Metrics Server** | Prometheus HTTP endpoint (port 8000) for metrics collection |

---

## 5. DEPLOYMENT ARCHITECTURE

```
┌──────────────────────────────────────────────────────┐
│           APPLICATION CONTAINER                      │
│  ┌────────────────────────────────────────────────┐  │
│  │  Python Application                            │  │
│  │  ├─ main.py (entry point)                     │  │
│  │  ├─ agents/ (6 agents)                        │  │
│  │  ├─ services/ (8+ services)                   │  │
│  │  ├─ core/ (infrastructure modules)            │  │
│  │  └─ observability/                            │  │
│  └────────────────────────────────────────────────┘  │
└──────────────┬───────────────────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
    ▼          ▼          ▼
┌────────┐ ┌──────────┐ ┌──────────┐
│Memory  │ │Redis     │ │Secrets   │
│(local) │ │(optional)│ │(Key      │
│        │ │          │ │Vault)    │
└────────┘ └──────────┘ └──────────┘
    │          │          │
    └──────────┼──────────┘
               │
    ┌──────────┼──────────────┐
    │          │              │
    ▼          ▼              ▼
┌────────┐ ┌─────────┐  ┌───────────┐
│Confluence
│ │ServiceNow│  │Azure      │
│ │          │  │Foundry    │
└────────┘ └─────────┘  └───────────┘
```

---

## 6. EXTERNAL INTEGRATIONS

### 6.1 Required (MVP)
- **None** - Platform works in demo/dry-run mode with mock data

### 6.2 Optional (Production)

| System | Use Case | Type | Status |
|--------|----------|------|--------|
| **Confluence** | Business knowledge retrieval | REST API | Integrated (fallback mode) |
| **ServiceNow** | Enterprise ticketing | REST API | Integrated (dry-run mode) |
| **Jira** | Issue tracking | REST API | Integrated (dry-run mode) |
| **Azure Foundry** | LLM summarization/clarification | SDK | Integrated (graceful fallback) |
| **Azure Key Vault** | Secrets management | SDK | Integrated (graceful fallback) |
| **Redis** | Distributed memory | Connection | Optional |
| **Prometheus** | Metrics collection | HTTP Endpoint (port 8000) | Built-in |

---

## 7. FEATURE MATRIX

| Feature | Layer | Implementation | Status |
|---------|-------|-----------------|--------|
| Persona Detection | Router | Heuristic-based (1-2 msgs) | ✅ |
| Intent Classification | Router | Keyword matching + confidence | ✅ |
| Progressive Form Filling | Agent | Step-by-step guidance | ✅ |
| RBAC | Core | Permission-based gating | ✅ |
| Conversation Memory | Core | In-memory / Redis | ✅ |
| Analytics | Core | Metrics engine + analytics | ✅ |
| Auto-triage | Agent | Ticket classification | ✅ |
| Priority Detection | Service | Keyword-based heuristics | ✅ |
| Ticketing Integration | Service | ServiceNow/Jira adapters | ✅ |
| Handoff Escalation | Agent | Context packaging + routing | ✅ |
| Audit Logging | Core | Secure event logging | ✅ |
| Hallucination Guards | Agent | Never guess + "I don't know" | ✅ |
| Checklist Generation | Service | Dynamic checklist creation | ✅ |
| Data Export | Service | JSON/YAML/Table export | ✅ |
| Feedback Collection | Service | User satisfaction tracking | ✅ |

---

## 8. DATA MODELS (Key Entities)

### 8.1 Session
```python
{
  "session_id": "demo-support-2",
  "persona": "end_user",  # or business_user, admin
  "messages": [...],
  "intents": [...],
  "memory": {...},
  "ticket_id": "DRY-xxx",
  "escalated": False,
  "created_at": "2026-02-06T15:00:00Z"
}
```

### 8.2 Intent Detection Result
```python
{
  "intent": "triage",  # or support, docs, guidance, unknown
  "confidence": 0.98,
  "matched_keywords": ["access", "denied"],
  "message": "User message",
  "timestamp": "..."
}
```

### 8.3 Ticket Payload
```python
{
  "summary": "Users are seeing access denied...",
  "description": "Full description",
  "issue_type": "Access",  # or Incident, Request, etc.
  "priority": "P3",
  "team": "Identity Team",
  "sla_minutes": 1440
}
```

### 8.4 Persona
```python
{
  "type": "end_user",  # or business_user, admin
  "confidence": 0.75,
  "detected_at": "msg_1",
  "indicators": ["language_level", "technical_depth"]
}
```

---

## 9. CONFIGURATION & ENVIRONMENT

### 9.1 Environment Variables
```
# Azure Integration
TENANT_ID=...
CLIENT_ID=...
CLIENT_SECRET=...
PROJECT_ENDPOINT=...
AZURE_KEY_VAULT_URI=...

# Confluence
CONFLUENCE_URL=...
CONFLUENCE_API_TOKEN=...

# Ticketing
JIRA_URL=...
JIRA_API_TOKEN=...
SNOW_URL=...
SNOW_API_TOKEN=...

# Memory & Storage
REDIS_URL=... (optional)
REDIS_LOCK_TIMEOUT=...
REDIS_MAX_TURNS=...

# Observability
LOG_LEVEL=INFO
AUDIT_LOG_FILE=audit.log

# Behavior
TICKETING_DRY_RUN=true
```

---

## 10. SECURITY CONSIDERATIONS

| Concern | Mitigation |
|---------|-----------|
| **Secret Leakage** | Use Azure Key Vault + environment variables (no hardcoding) |
| **Access Control** | RBAC manager gates sensitive features |
| **Audit Trail** | All decisions logged to audit.log (with disk-full fallback) |
| **Hallucination** | Never guess; always say "I don't know" |
| **Escalation** | Handoff agent packages context securely |
| **Rate Limiting** | Recommended for production (not in MVP) |

---

## 11. SCALING CONSIDERATIONS

| Dimension | MVP | Production |
|-----------|-----|-----------|
| **Memory** | In-memory dict | Redis (distributed) |
| **Locking** | None | Redis distributed locks |
| **Instances** | Single | Multiple (behind load balancer) |
| **Models** | Heuristics | Azure Foundry (LLM) |
| **Metrics** | Prometheus (port 8000) | Prometheus + time-series DB |
| **Ticketing** | Dry-run | Live integrations |

---

## 12. DIAGRAM LEGEND FOR VISUAL CREATION

### Colors Scheme
- **Blue**: Agent components
- **Green**: Core infrastructure
- **Yellow**: External services
- **Red**: Data flows
- **Purple**: Observability

### Component Shapes
- **Rectangle**: Services/modules
- **Diamond**: Decision points
- **Oval**: External systems
- **Cylinder**: Data storage

### Key Flows
1. **User → Supervisor**: Message routing
2. **Supervisor → Agents**: Intent-based dispatch
3. **Agents → Services**: Data processing
4. **Services → External APIs**: Integration calls
5. **All → Analytics/Audit**: Observability feedback

---

## 13. MVPS vs PRODUCTION READINESS

### Current MVP Includes:
✅ Intent detection (heuristic)
✅ Persona detection (heuristic)
✅ All 6 agents
✅ All core modules
✅ RBAC framework
✅ Analytics engine
✅ Audit logging (with fallback)
✅ Dry-run ticketing
✅ In-memory conversation memory
✅ Graceful degradation (fallbacks everywhere)

### For Production, Add:
⚙️ Azure Foundry LLM integration (currently graceful fallback)
⚙️ Live Confluence integration
⚙️ Live ServiceNow/Jira ticket creation
⚙️ Redis for distributed memory
⚙️ Rate limiting & throttling
⚙️ Authentication & authorization
⚙️ Advanced monitoring & alerting
⚙️ Load balancing for multi-instance

---

## 14. QUICK START FOR DIAGRAM TOOL

Use this information to create diagrams in:
- **Miro/Lucidchart**: Copy component names and relationships
- **Visio**: Import this structure as swimlanes (User → Supervisor → Agents → Services)
- **PlantUML/Draw.io**: Use the ASCII flows provided above
- **Figma**: Design a detailed UI mockup with component layers

**Key Dimensions**:
- 6 agents (horizontal layer)
- 4-5 core modules (vertical infrastructure)
- 8+ services (data layer)
- 3+ external integrations (right side)
- Analytics/Audit (observability layer)

