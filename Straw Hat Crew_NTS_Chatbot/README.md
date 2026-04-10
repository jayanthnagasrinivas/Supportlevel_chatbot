# Agentic AI Support Platform (Demo)

Overview
--------
This repository contains a production-minded, modular Python demo of an enterprise-grade
Agentic AI Support Platform designed for non-technical and business users. It demonstrates:

**Core Capabilities:**
- Supervisor/Router Agent for intent detection and routing
- End-User Support Agent with progressive form filling
- Business Knowledge Agent (Confluence RAG) for documentation retrieval and summarization
- Automated Issue Triage Agent for classification and ticket payload generation
- Ticketing integration layer (SNOW/JIRA) with dry-run mode
- Simple in-memory conversation memory

**Enterprise Features:**
- 🧠 **Persona Detection** - Automatically classifies users as end_user, business_user, or admin
- 🔒 **RBAC** - Role-Based Access Control gates access to internal docs and admin functions
- 📊 **Analytics Engine** - Tracks conversation metrics, drop-off points, popular queries
- 🤝 **Handoff Detection** - Intelligent escalation to human support
- 📋 **Application Guidance** - Step-by-step forms with validation and progress tracking
- 🗂️ **Structured Data Collection** - Exports user data as JSON/YAML/Table
- 📝 **Checklist Generator** - Creates downloadable checklists for different use cases
- 🎫 **Ticket Priority Auto-Detection** - Suggests priority based on keywords and severity
- 📚 **Business Docs Agent** - Specialized agent for ops/support with version comparison
- 🛡️ **Hallucination Guards** - Never guesses; always says "I don't know" when uncertain

Architecture
------------
- `agents/` - Supervisor, domain agents, and specialized agents
- `services/` - Confluence RAG, Ticketing, Checklist, Data Structurer
- `core/` - Memory, intent detection, persona classification, RBAC, analytics
- `observability/` - Metrics and audit logging
- `main.py` - CLI runner with enterprise features
- `demo_conversation.py` - scripted demo flows

Key Modules:
- `core/persona_classifier.py` - Detects user type in first 1-2 messages
- `core/rbac.py` - Role-Based Access Control manager
- `core/analytics.py` - Conversation metrics and insights
- `agents/handoff_agent.py` - Escalation and human handoff
- `agents/application_agent.py` - Progressive form-filling with step tracking
- `agents/business_docs_agent.py` - Business user documentation assistant
- `services/ticket_analyzer.py` - Priority suggestion and ticket lifecycle
- `services/checklist_generator.py` - Downloadable checklists
- `services/data_structurer.py` - Structured data export (JSON/YAML)

Security note: This demo intentionally uses environment variables for all credentials. Do NOT
store secrets in code. Use a secrets manager or environment variables in production.

Getting Started
---------------
1. Copy `.env.example` to `.env` and fill in values.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the demo: `python main.py` and type `demo` at the prompt.

Interactive Commands:
- `demo` — Run the scripted demo
- `metrics` — Print telemetry snapshot
- `analytics` — View conversation analytics (intents, drop-off points, etc.)
- `audit` — View recent audit events
- `checklists` — List available checklists
- `checklist <type>` — Generate a specific checklist (e.g., `checklist individual_membership`)
- `quit` — Exit

Run tests
---------
- Create and activate a virtual environment, install dev dependencies, and run tests:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
# For development (tests, linters), install dev requirements:
pip install -r requirements-dev.txt
python -m pytest -q
```

Business Impact
---------------
- Non-technical users can be guided to resolve common tasks via progressive forms and
  documentation lookups, reducing support load.
- Automated triage helps prioritize and route incidents faster, improving MTTR.
- Modular architecture eases integration with enterprise systems (Confluence, ServiceNow, Jira).

Extending to Production
-----------------------
- Integrate Azure AI Foundry (gpt-4o-mini) via `services.azure_foundry_client.AzureFoundryClient` for summarization, clarifying questions, and explainability. The client includes retry/backoff using `tenacity`, configurable model (`AZURE_FOUNDRY_MODEL`), and graceful fallback to heuristics when unavailable.
- Integrate Confluence using `services.confluence_client.ConfluenceClient`.
- Swap `core.Memory` with `core.memory_redis.RedisMemory` by setting `REDIS_URL` in the environment for persistence and multi-instance deployments. The Redis implementation supports distributed locks to ensure safe concurrent access across multiple instances. Configure `REDIS_LOCK_TIMEOUT` and `REDIS_LOCK_RETRY` for production tuning and set `REDIS_MAX_TURNS` to cap per-session memory growth.
- Add authentication guidance, request auditing (file `audit.log`), telemetry (Prometheus endpoint), and rate limiting as next steps.

Key Vault & Secrets
-------------------
This project supports securely loading secrets from Azure Key Vault at runtime.

- Set `AZURE_KEY_VAULT_URI` in your environment to point to your vault (e.g., https://myvault.vault.azure.net/).
- The `core.secrets.load_secrets_from_keyvault()` helper uses `DefaultAzureCredential` and
  will populate environment variables for keys like `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`, `AZURE_TENANT_ID`, `CONFLUENCE_API_TOKEN`, `JIRA_API_TOKEN`, etc.
- For GitHub Actions, use `azure/login` with a service principal (store the JSON in `AZURE_CREDENTIALS` secret) and call `az keyvault secret show` as shown in `.github/workflows/keyvault_example.yml`.

Security Notes
--------------
- Never commit `AZURE_KEY_VAULT_URI` or any secrets to git. Use platform secrets (e.g., GitHub repo secrets) or Azure Key Vault.
- Use Managed Identities for Azure-hosted workloads where possible to avoid long-lived credentials.

New Feature Highlights
----------------------
This demo includes additional enterprise-grade features added for production-readiness and hackathon scoring:

- Self-Clarification Loop (confidence threshold configurable) ✅
- Multi-Agent Silent Debate: Support suggests, Triage validates, Supervisor selects ✅
- Hallucination Guardrail for documentation (explicit fallback message) ✅
- Improved Confluence RAG with TF-IDF re-ranking, snippet extraction, and embedding-ready outputs (uses `scikit-learn` when available) ✅
- Explainability Panel: responses include `why`, `sources`, and `confidence` ✅
- Progressive Disclosure + Smart Defaults in the Support Agent ✅
- One-Click Ticket Preview + Create (human-in-the-loop) ✅
- Auto-Resolution Suggestions with mock success rates ✅
- Feedback Loop & Pattern Memory for continuous improvement ✅
- Confidence thresholds controlling behavior (auto-suggest/confirm/escalate) ✅
- SLA Awareness for priorities (P1–P4) ✅
- Simple Telemetry & Audit Logging (file-based) ✅
- Policy-aware checkpoints can be added (mock examples present) ✅
- Demo modes: `demo_fast`, `demo_safe`, `demo_verbose` for hackathon scenarios ✅
- Executive Summary feature to produce C-level summaries ✅

License & Notes
---------------
- For demo/hackathon use. Not for production without security review.
