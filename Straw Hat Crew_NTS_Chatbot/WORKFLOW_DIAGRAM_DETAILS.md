# NTS - Agentic AI Support Platform
## Workflow Diagram Details (MVP)

---

## 1. MAIN USER WORKFLOW (Entry to Resolution)

```
START (User Message)
    │
    ▼
┌─────────────────────────────────────┐
│ STEP 1: MESSAGE RECEPTION           │
│ - Receive user input                │
│ - Create/retrieve session           │
│ - Log interaction                   │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│ STEP 2: PERSONA DETECTION           │
│ (First 1-2 messages)                │
│ - Analyze language & complexity     │
│ - Classify: end_user /              │
│   business_user / admin             │
│ - Cache persona for session         │
│ - Confidence: 0.3-0.95              │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│ STEP 3: INTENT DETECTION            │
│ - Keyword matching                  │
│ - Confidence scoring                │
│ - Possible intents:                 │
│   • support (0.98)                  │
│   • triage (0.75)                   │
│   • docs (0.85)                     │
│   • guidance (0.70)                 │
│   • unknown (0.35)                  │
└──────────┬──────────────────────────┘
           │
           ▼
┌──────────────────────┐
│ CONFIDENCE CHECK     │
└────┬─────────────┬───┘
     │             │
   HIGH          LOW
  (>0.7)        (<0.7)
     │             │
     ▼             ▼
┌──────────┐  ┌─────────────────────┐
│ROUTE TO  │  │ ASK CLARIFICATION   │
│AGENT     │  │ - Generate Q from   │
│          │  │   Azure or default  │
│          │  │ - Wait for response │
│          │  │ - Retry detection   │
└──────────┘  └──────┬──────────────┘
              │
              └──────────┬──────────┐
                         │ (now higher confidence)
                         ▼
                    ┌──────────┐
                    │ROUTE TO  │
                    │AGENT     │
                    └──────────┘
                         │
                         ▼
┌─────────────────────────────────────┐
│ STEP 4: RBAC PERMISSION CHECK       │
│ - Verify user role vs intent        │
│ - end_user: support, guidance       │
│ - business_user: docs, support      │
│ - admin: all features               │
│ - Allowed? Continue : Deny          │
└──────────┬──────────────────────────┘
           │
      ┌────┴─────┐
      │           │
    YES          NO
     │            │
     ▼            ▼
   ROUTE    ┌─────────────────┐
   AGENT    │ DENY ACCESS     │
            │ - Log violation │
            │ - Inform user   │
            │ - Escalate?     │
            └─────────────────┘

   ROUTE    (Continue with agent)
   AGENT
     │
     ▼
┌─────────────────────────────────────┐
│ STEP 5: AGENT HANDLING              │
│ (Based on detected intent)          │
│ - Process with specialist agent     │
│ - Collect info if needed            │
│ - Generate response/action          │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│ STEP 6: HANDOFF ESCALATION CHECK    │
│ - Analyze response for escalation   │
│   triggers:                         │
│   • Multiple clarifications         │
│   • Low confidence after 2+ cycles  │
│   • Complex issue                   │
│   • User explicitly asks            │
│   • Policy violation                │
└──────────┬──────────────────────────┘
           │
      ┌────┴─────────┐
      │              │
   HANDOFF         CONTINUE
      │              │
      ▼              ▼
┌──────────┐   ┌─────────────┐
│ESCALATE  │   │DELIVER      │
│TO HUMAN  │   │RESPONSE     │
│SUPPORT   │   └────┬────────┘
└──────────┘        │
      │             ▼
      │   ┌─────────────────────────┐
      │   │ STEP 7: ANALYTICS &     │
      │   │ AUDIT LOGGING           │
      │   │ - Record interaction    │
      │   │ - Track metrics         │
      │   │ - Update analytics      │
      │   │ - Log audit event       │
      │   └────┬────────────────────┘
      │        │
      │        ▼
      │   ┌─────────────────────────┐
      │   │ STEP 8: TICKET          │
      │   │ CREATION (if triage)    │
      │   │ - Auto-priority         │
      │   │ - Team assignment       │
      │   │ - Create in SNOW/Jira   │
      │   │ - Dry-run mode (MVP)    │
      │   └────┬────────────────────┘
      │        │
      │        ▼
      │   ┌─────────────────────────┐
      │   │ STEP 9: FEEDBACK        │
      │   │ COLLECTION              │
      │   │ - Ask for rating        │
      │   │ - Record sentiment      │
      │   │ - Track patterns        │
      │   └────┬────────────────────┘
      │        │
      └────┬───┘
           │
           ▼
        END (Response/Ticket to User)
```

---

## 2. PERSONA DETECTION WORKFLOW

```
USER SENDS FIRST MESSAGE
    │
    ▼
┌──────────────────────────────────┐
│ ANALYZE MESSAGE CHARACTERISTICS  │
│ ├─ Word count                    │
│ ├─ Vocabulary complexity         │
│ ├─ Technical terms               │
│ ├─ Grammar/spelling              │
│ ├─ Question type                 │
│ └─ Context (if any)              │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ SCORING (0-1 scale for each type)        │
│                                          │
│ end_user characteristics:                │
│ - Non-technical vocabulary (+0.3)        │
│ - Simple questions (+0.2)                │
│ - Casual language (+0.2)                 │
│ - Help-seeking tone (+0.2)               │
│ - Result: 0.3-0.5 (low confidence)       │
│                                          │
│ business_user characteristics:           │
│ - Business context (+0.3)                │
│ - Process-oriented (+0.2)                │
│ - Documentation requests (+0.2)          │
│ - Compliance mentions (+0.2)             │
│ - Result: 0.6-0.8 (medium confidence)    │
│                                          │
│ admin characteristics:                   │
│ - Technical depth (+0.3)                 │
│ - System config requests (+0.2)          │
│ - Access control mentions (+0.2)         │
│ - Architecture knowledge (+0.2)          │
│ - Result: 0.8-0.95 (high confidence)     │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ SELECT HIGHEST SCORING TYPE      │
│ + Cache for session              │
│ + Use for RBAC decisions         │
│ + Personalize agent responses    │
└──────────────────────────────────┘
```

---

## 3. INTENT DETECTION WORKFLOW

```
USER MESSAGE + PERSONA CONTEXT
    │
    ▼
┌──────────────────────────────────────────┐
│ KEYWORD MATCHING (5 Intent Categories)   │
└──────────────────────────────────────────┘
    │
    ├─ SUPPORT Intent
    │  Keywords: help, assist, problem, need, 
    │            create, setup, how to, guide
    │  ├─ Found 1 keyword  → conf = 0.98
    │  └─ Found 2+ keywords → conf = 0.99
    │
    ├─ TRIAGE Intent
    │  Keywords: issue, error, bug, broken, 
    │            access denied, not working,
    │            fail, crash, down, urgent
    │  ├─ Found 1 keyword  → conf = 0.85
    │  └─ Found 2+ keywords → conf = 0.98
    │
    ├─ DOCS Intent
    │  Keywords: documentation, docs, manual,
    │            reference, guide, how-to,
    │            explain, tell me about
    │  ├─ Found 1 keyword  → conf = 0.75
    │  └─ Found 2+ keywords → conf = 0.90
    │
    ├─ GUIDANCE Intent
    │  Keywords: application, form, steps,
    │            checklist, setup, configure,
    │            onboard, process
    │  ├─ Found 1 keyword  → conf = 0.70
    │  └─ Found 2+ keywords → conf = 0.85
    │
    └─ UNKNOWN Intent
       ├─ No keywords match → conf = 0.35
       └─ Ambiguous input   → conf = 0.40
    
    ▼
┌──────────────────────────────────────────┐
│ CONFIDENCE SCORING                       │
│ base_score + persona_boost + context     │
│                                          │
│ Persona Boosts:                          │
│ - end_user asking for support → +0.05   │
│ - business_user asking for docs → +0.05│
│ - admin asking for config → +0.10       │
└──────────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────────┐
│ RETURN TOP INTENT + CONFIDENCE           │
│ Example:                                 │
│ {                                        │
│   "intent": "triage",                    │
│   "confidence": 0.98,                    │
│   "matched_keywords": ["access", "denied"]
│ }                                        │
└──────────────────────────────────────────┘
```

---

## 4. AGENT ROUTING WORKFLOW

```
INTENT DETECTED + CONFIDENCE CALCULATED
    │
    ▼
┌──────────────────────────────────────────────────┐
│ SELECT AGENT BASED ON INTENT                     │
└──────────────────────────────────────────────────┘
    │
    ├─ intent="support"   → SUPPORT AGENT
    │  ├─ Generate response
    │  ├─ Ask clarifications
    │  ├─ Suggest solutions
    │  └─ Offer documentation links
    │
    ├─ intent="triage"    → TRIAGE AGENT
    │  ├─ Classify issue type
    │  ├─ Assign priority (P1-P5)
    │  ├─ Suggest team
    │  ├─ Estimate SLA
    │  └─ Generate ticket payload
    │
    ├─ intent="docs"      → BUSINESS DOCS AGENT
    │  ├─ Query Confluence
    │  ├─ Retrieve documents
    │  ├─ Summarize content
    │  ├─ Compare versions
    │  └─ Check RBAC access
    │
    ├─ intent="guidance"  → APPLICATION GUIDANCE AGENT
    │  ├─ Present progressive form
    │  ├─ Track step progress
    │  ├─ Validate inputs
    │  ├─ Collect structured data
    │  └─ Generate checklist
    │
    └─ intent="unknown"   → ASK CLARIFICATION
       ├─ Generate clarifying question
       ├─ Wait for user response
       ├─ Re-detect intent
       └─ Retry routing
```

---

## 5. TRIAGE & TICKET CREATION WORKFLOW

```
USER REPORTS ISSUE
    │
    ▼
┌──────────────────────────────────────────┐
│ TRIAGE AGENT ANALYZES ISSUE              │
│ - Parse free-text description            │
│ - Extract key information                │
│ - Identify patterns                      │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ CLASSIFY ISSUE TYPE                      │
│ - Access (security/permissions)          │
│ - Incident (system outage)               │
│ - Request (feature/change)               │
│ - Problem (bug/defect)                   │
│ - Question (info request)                │
│ Confidence: 0.5-0.95                     │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ DETECT PRIORITY (P1-P5)                  │
│                                          │
│ Keywords scoring:                        │
│ P1 (Critical):                           │
│  - "all users", "down", "urgent"         │
│  - Impact: system-wide, high severity    │
│                                          │
│ P2 (High):                               │
│  - "multiple users", "blocked"           │
│  - Impact: business impact               │
│                                          │
│ P3 (Medium):                             │
│  - "some users", "workaround exists"     │
│  - Impact: moderate                      │
│                                          │
│ P4 (Low):                                │
│  - "single user", "nice to have"         │
│  - Impact: cosmetic/minor                │
│                                          │
│ P5 (Minimal):                            │
│  - "documentation", "enhancement"        │
│  - Impact: future improvement            │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ ASSIGN TEAM                              │
│ - Identity Team (Access issues)          │
│ - Infrastructure (System issues)         │
│ - Development (Bug reports)              │
│ - Operations (Operational issues)        │
│ - Support (General requests)             │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ GENERATE TICKET PAYLOAD                  │
│ {                                        │
│   "summary": "...",                      │
│   "description": "...",                  │
│   "issue_type": "Access",                │
│   "priority": "P3",                      │
│   "team": "Identity Team",               │
│   "sla_minutes": 1440,                   │
│   "confidence": 0.75                     │
│ }                                        │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ SHOW PREVIEW TO USER                     │
│ - Display ticket details                 │
│ - Ask: create / edit / preview            │
│ - Allow editing if needed                │
└──────────┬───────────────────────────────┘
           │
      ┌────┴──────┬──────────┐
      │            │          │
   CREATE        EDIT      PREVIEW
      │            │          │
      ▼            ▼          ▼
   PROCESS    MODIFY      SHOW DETAILS
     │          │          │
     └────┬─────┘          │
          │                │
          ▼                ▼
    ┌──────────────────────┐
    │ CREATE TICKET        │
    │ - Call SNOW/Jira API │
    │ - (dry-run in MVP)   │
    │ - Generate ticket ID │
    │ - DRY-xxxxxxxx       │
    └──────────┬───────────┘
               │
               ▼
    ┌──────────────────────┐
    │ RETURN TO USER       │
    │ - Ticket created!    │
    │ - Ticket ID: DRY-xxx │
    │ - Next steps         │
    └──────────────────────┘
```

---

## 6. CLARIFICATION LOOP WORKFLOW

```
LOW CONFIDENCE INTENT DETECTED
(confidence < 0.7)
    │
    ▼
┌──────────────────────────────────────────┐
│ GENERATE CLARIFYING QUESTION             │
│                                          │
│ Option 1: Azure Foundry (if available)   │
│ ├─ Model generates specific question     │
│ ├─ Considers persona                     │
│ └─ Natural language                      │
│                                          │
│ Option 2: Fallback Heuristic             │
│ ├─ "Are you looking for help with       │
│ │  application guidance, documentation, │
│ │  or are you reporting an issue?"      │
│ └─ Always available                      │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ ASK USER                                 │
│ "To make sure I get this right, could    │
│  you clarify whether..."                 │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ WAIT FOR RESPONSE                        │
│ (No timeout in MVP; unlimited retries)   │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ RE-DETECT INTENT FROM RESPONSE           │
│ - Run intent detection again             │
│ - Check confidence improvement           │
└──────────┬───────────────────────────────┘
           │
      ┌────┴───────┐
      │             │
   IMPROVED    NO IMPROVEMENT
      │             │
      ▼             ▼
   ROUTE        ASK AGAIN
   AGENT        (Loop back)
      │             │
      │      ┌──────┴──────┐
      │      │             │
      │      ▼             ▼
      │   AFTER 2      ESCALATE
      │   CLARIFICATIONS
      │      │
      │      ▼
      │   TRY HANDOFF
      │
      └─────────┬─────────────┘
                │
                ▼
          PROCEED WITH
          ROUTING
```

---

## 7. HANDOFF & ESCALATION WORKFLOW

```
AGENT PROCESSING MESSAGE
    │
    ▼
┌──────────────────────────────────────────┐
│ CHECK ESCALATION TRIGGERS                │
│                                          │
│ Trigger 1: Low Confidence Loop           │
│ ├─ 2+ clarification rounds failed        │
│ └─ Still confidence < 0.6                │
│                                          │
│ Trigger 2: Complex Issue                 │
│ ├─ Priority = P1 or P2                   │
│ ├─ Multiple system components            │
│ └─ Needs human judgment                  │
│                                          │
│ Trigger 3: User Request                  │
│ ├─ Keywords: "human", "agent", "help"    │
│ ├─ "speak to someone"                    │
│ └─ Explicit escalation request           │
│                                          │
│ Trigger 4: Policy Violation              │
│ ├─ RBAC denial                           │
│ ├─ Security concern detected             │
│ └─ Compliance issue                      │
│                                          │
│ Trigger 5: System Failure                │
│ ├─ External API error                    │
│ ├─ Hallucination risk detected           │
│ └─ Cannot provide confident answer       │
└──────────┬───────────────────────────────┘
           │
      ┌────┴─────┐
      │           │
   ESCALATE   CONTINUE
      │           │
      ▼           │
┌──────────────────────────────────┐
│ HANDOFF AGENT PREPARES CONTEXT   │
│ - Summarize conversation         │
│ - Identify user intent           │
│ - Highlight key facts            │
│ - Provide persona info           │
│ - Include analytics              │
└──────────┬──────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ PACKAGE HANDOFF CONTEXT          │
│ {                                │
│   "session_id": "demo-2",        │
│   "persona": "end_user",         │
│   "intent": "complex_support",   │
│   "confidence": 0.35,            │
│   "conversation_summary": "...", │
│   "escalation_reason": "...",    │
│   "support_tier": "TIER1",       │
│   "priority": "P2",              │
│   "metadata": {...}              │
│ }                                │
└──────────┬──────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ NOTIFY HUMAN SUPPORT             │
│ "Connecting you to human support"│
│ Session ID: demo-2               │
│ Email: support@example.com       │
│ Support Tier: TIER1              │
└──────────┬──────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│ LOG ESCALATION                   │
│ - Record escalation event        │
│ - Update analytics               │
│ - Track handoff count            │
│ - Monitor escalation patterns    │
└──────────┬──────────────────────┘
           │
           ▼
    WAIT FOR HUMAN
    (Out of scope for MVP)
```

---

## 8. RBAC PERMISSION CHECK WORKFLOW

```
USER ACTION REQUESTED
    │
    ▼
┌──────────────────────────────────────────┐
│ RETRIEVE USER PERSONA                    │
│ - From session cache                     │
│ - Type: end_user / business_user / admin │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ DEFINE PERMISSION MATRIX                 │
│                                          │
│ end_user (basic access):                 │
│ ✓ support_questions                      │
│ ✓ application_guidance                   │
│ ✓ public_documentation                   │
│ ✗ admin_docs                             │
│ ✗ system_configuration                   │
│                                          │
│ business_user (elevated):                │
│ ✓ all end_user permissions               │
│ ✓ internal_documentation                 │
│ ✓ business_processes                     │
│ ✓ checklist_generation                   │
│ ✗ system_admin_access                    │
│                                          │
│ admin (full access):                     │
│ ✓ all permissions                        │
│ ✓ system_admin_features                  │
│ ✓ audit_logs                             │
│ ✓ user_management                        │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ CHECK REQUESTED ACTION                   │
│ against user's permission level          │
└──────────┬───────────────────────────────┘
           │
      ┌────┴─────┐
      │           │
   ALLOWED   DENIED
      │           │
      ▼           ▼
   PROCEED   ┌──────────────────┐
             │ DENY ACCESS      │
             │ - Log violation  │
             │ - Inform user    │
             │ - Suggest tier   │
             │ - Escalate?      │
             └──────────────────┘
```

---

## 9. APPLICATION GUIDANCE WORKFLOW

```
USER REQUESTS APPLICATION SETUP HELP
    │
    ▼
┌──────────────────────────────────────────┐
│ PRESENT FORM STRUCTURE                   │
│ Step 1 of 5: Basic Information           │
│ - Application Name (required)            │
│ - Description (optional)                 │
│ - Owner Email (required)                 │
│ - Visibility (public/private)            │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ COLLECT INPUT                            │
│ - Display step                           │
│ - Ask for each field                     │
│ - Validate immediately                   │
│ - Show progress bar (1/5)                │
└──────────┬───────────────────────────────┘
           │
      ┌────┴──────┐
      │            │
   VALID      INVALID
      │            │
      ▼            ▼
   CONTINUE   ┌─────────────────┐
              │ ASK FOR FIX      │
              │ - Show error msg │
              │ - Suggest format │
              │ - Retry input    │
              └────┬────────────┘
                   │
                   └────────────┐
                                │
                                ▼
                              NEXT STEP
                                │
                                ▼
                    ┌──────────────────────┐
                    │ STEP 2: FEATURES     │
                    │ - Multi-user access  │
                    │ - API integration    │
                    │ - Real-time sync     │
                    │ - Audit logging      │
                    │ (Progress: 2/5)      │
                    └──────────┬───────────┘
                               │
                    (Repeat collection loop)
                               │
                    ┌──────────┴────┐
                    │               │
                    ▼               ▼
                  STEP 3   ...   STEP 5
                    │
              (After all steps)
                    │
                    ▼
┌──────────────────────────────────────────┐
│ COLLECT & STRUCTURE DATA                 │
│ {                                        │
│   "app_name": "MyEnterpriseApp",         │
│   "description": "...",                  │
│   "owner_email": "owner@example.com",    │
│   "visibility": "private",               │
│   "features": [...],                     │
│   "team_members": [...],                 │
│   "sla_requirements": "..."              │
│ }                                        │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ GENERATE CHECKLIST                       │
│ - Download checklist (PDF/Markdown)      │
│ - Step-by-step setup guide               │
│ - Role assignments                       │
│ - Validation requirements                │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ EXPORT STRUCTURED DATA                   │
│ - JSON format (for API)                  │
│ - YAML format (for config)               │
│ - Table format (for review)              │
└──────────┬───────────────────────────────┘
           │
           ▼
    GUIDANCE COMPLETE
    (Offer next steps)
```

---

## 10. ERROR HANDLING WORKFLOW

```
ANY OPERATION FAILS
    │
    ▼
┌──────────────────────────────────────────┐
│ IDENTIFY ERROR TYPE                      │
└──────────────────────────────────────────┘
    │
    ├─ File I/O Error (audit.log disk full)
    │  ├─ Catch OSError
    │  ├─ Log to stderr
    │  ├─ Continue operation
    │  └─ Silently fail (graceful)
    │
    ├─ External API Error (Confluence down)
    │  ├─ Retry with exponential backoff
    │  ├─ Max 3 retries (tenacity)
    │  ├─ Fallback to heuristics
    │  └─ Inform user: "Using cached data"
    │
    ├─ Authentication Error (Token expired)
    │  ├─ Refresh credential
    │  ├─ Retry operation
    │  ├─ If fails: Escalate
    │  └─ Log security event
    │
    ├─ Parsing Error (Invalid JSON response)
    │  ├─ Log error details
    │  ├─ Return empty result
    │  ├─ Suggest alternative
    │  └─ Don't guess/hallucinate
    │
    └─ Timeout Error (Service slow)
       ├─ Abort after 30s
       ├─ Retry with backoff
       ├─ Fallback to heuristics
       └─ Inform user
    
    ▼
┌──────────────────────────────────────────┐
│ RECOVERY ACTION                          │
└──────────────────────────────────────────┘
    │
    ├─ RETRY (for transient errors)
    │  ├─ Up to 3 times
    │  ├─ Exponential backoff
    │  └─ Then fallback
    │
    ├─ FALLBACK (to heuristics)
    │  ├─ Use local rules
    │  ├─ Reduced confidence
    │  └─ Continue operation
    │
    ├─ ESCALATE (for critical errors)
    │  ├─ Can't recover
    │  ├─ Human judgment needed
    │  └─ Alert support team
    │
    └─ FAIL GRACEFULLY
       ├─ Inform user clearly
       ├─ Suggest alternatives
       ├─ Don't show error details
       └─ Log for debugging
```

---

## 11. FEEDBACK & ANALYTICS WORKFLOW

```
INTERACTION COMPLETE
    │
    ▼
┌──────────────────────────────────────────┐
│ RECORD INTERACTION METRICS               │
│ - Session ID                             │
│ - User persona                           │
│ - Intent detected                        │
│ - Agent used                             │
│ - Response quality                       │
│ - Time taken                             │
│ - Escalated? Yes/No                      │
│ - Ticket created? Yes/No                 │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ UPDATE ANALYTICS ENGINE                  │
│ - Add to conversation metrics            │
│ - Update intent frequency                │
│ - Track drop-off points                  │
│ - Update persona distribution            │
│ - Calculate satisfaction trend           │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ COLLECT USER FEEDBACK                    │
│ "Was this helpful? (Yes / No)"           │
│                                          │
│ If Yes:                                  │
│ ├─ Record positive feedback              │
│ ├─ Thank user                            │
│ └─ Ask for additional comments           │
│                                          │
│ If No:                                   │
│ ├─ Record negative feedback              │
│ ├─ Ask why? (multiple choice)            │
│ ├─ Collect improvement suggestions       │
│ └─ Escalate if needed                    │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ LOG AUDIT EVENT                          │
│ {                                        │
│   "ts": "2026-02-06T15:00:00Z",          │
│   "event": "interaction_complete",       │
│   "session_id": "demo-2",                │
│   "persona": "end_user",                 │
│   "intent": "triage",                    │
│   "agent": "TriageAgent",                │
│   "escalated": true,                     │
│   "feedback": "not_helpful",             │
│   "confidence": 0.75                     │
│ }                                        │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ GENERATE METRICS SNAPSHOT                │
│ - Total interactions: 10                 │
│ - Successful resolutions: 7              │
│ - Escalations: 3                         │
│ - Avg confidence: 0.82                   │
│ - Most common intent: triage             │
│ - Satisfaction rate: 70%                 │
└──────────┬───────────────────────────────┘
           │
           ▼
    INTERACTION LOGGED
    (Data ready for insights)
```

---

## 12. ADMIN/BUSINESS USER WORKFLOWS

### 12.1 Analytics Review Workflow
```
ADMIN REQUESTS ANALYTICS
    │
    ▼
┌──────────────────────────────────────────┐
│ FETCH ANALYTICS DATA                     │
│ - Total conversations: 100               │
│ - By intent: {triage: 40, support: 50}  │
│ - By persona: {end_user: 70, ...}        │
│ - Drop-off points: {step_2: 15}          │
│ - Satisfaction: 72%                      │
│ - Escalation rate: 30%                   │
│ - Avg resolution time: 5 mins            │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ DISPLAY ANALYTICS DASHBOARD              │
│ (Charts, trends, insights)               │
│ Recommendations:                         │
│ - Improve docs for support intents       │
│ - Increase clarification questions       │
│ - Train on triage priority detection     │
└──────────────────────────────────────────┘
```

### 12.2 Checklist Generation Workflow
```
BUSINESS USER REQUESTS CHECKLIST
    │
    ▼
┌──────────────────────────────────────────┐
│ SELECT CHECKLIST TYPE                    │
│ - individual_membership (most common)    │
│ - team_setup                             │
│ - vendor_onboarding                      │
│ - compliance_audit                       │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ GENERATE CHECKLIST                       │
│ - Fetch template                         │
│ - Populate with user context             │
│ - Add custom steps if needed             │
│ - Format for download                    │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ EXPORT OPTIONS                           │
│ - PDF (printable)                        │
│ - Markdown (editable)                    │
│ - JSON (for systems)                     │
└──────────────────────────────────────────┘
```

---

## 13. MULTI-TURN CONVERSATION WORKFLOW

```
SESSION START
    │
    ▼
┌──────────────────────────────────────────┐
│ USER TURN 1: "I have a problem"          │
│                                          │
│ System: Low confidence (0.35)            │
│ ├─ Detect persona: end_user             │
│ ├─ Detect intent: unknown               │
│ └─ Ask clarification                    │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ AGENT TURN 1:                            │
│ "To make sure I get this right, can you │
│  confirm whether you want help with     │
│  application guidance, documentation,   │
│  or are you reporting an issue?"        │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ USER TURN 2: "I need help creating an    │
│  application"                            │
│                                          │
│ System: High confidence (0.98)           │
│ ├─ Detect intent: support               │
│ ├─ Confidence improved!                 │
│ └─ Route to agent                       │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ SUPPORT AGENT TURN 1:                    │
│ "I can help with that. What's the name  │
│  of your application and what does it   │
│  need to do?"                            │
│ (Progress form: Step 1/5)                │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ USER TURN 3: "MyEnterpriseApp. Short     │
│  app to manage accounts"                 │
│                                          │
│ System: Validate input                   │
│ ├─ Store in session memory              │
│ ├─ Check for escalation triggers        │
│ └─ Continue form                        │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ SUPPORT AGENT TURN 2:                    │
│ "Great! Is this app public or private?" │
│ (Progress form: Step 2/5)                │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ USER TURN 4: "Private"                   │
│                                          │
│ System: Check escalation triggers        │
│ ├─ 3+ unclear responses detected        │
│ ├─ User frustrated (inferred)           │
│ └─ Escalate to human support            │
└──────────┬───────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│ HANDOFF AGENT:                           │
│ "Connecting you to human support..."    │
│ Session: demo-support-2                 │
│ Context packaged with all conversation  │
│ history, user info, attempted actions   │
└──────────────────────────────────────────┘
```

---

## 14. DECISION TREE - INTENT VS RESPONSE TYPE

```
┌─────────────────────────────────────────────────────┐
│                   USER MESSAGE                      │
└──────────────────────┬────────────────────────────┘
                       │
         ┌─────────────┴──────────────────────┐
         │                                    │
    INTENT MATCH?               NO KEYWORDS DETECTED
         │                                    │
         │                          Intent = UNKNOWN
         │                          Conf = 0.35
         │                                    │
    ┌────┴────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────────┐
│ ROUTE BY CONFIDENCE                      │
└──────────────────────────────────────────┘
    │
    ├─ Conf >= 0.8
    │  └─> Route to agent immediately
    │
    ├─ 0.6 <= Conf < 0.8
    │  └─> Route with 1 clarification ready
    │
    ├─ 0.4 <= Conf < 0.6
    │  └─> Ask clarification before routing
    │
    └─ Conf < 0.4
       └─> Ask clarification + multiple attempts
```

---

## 15. MVP vs PRODUCTION WORKFLOW DIFFERENCES

| Aspect | MVP | Production |
|--------|-----|-----------|
| **Intent Detection** | Keyword heuristics | LLM-based (Azure Foundry) |
| **Persona Classification** | Message analysis | Multi-turn + behavioral data |
| **Clarification Questions** | Hardcoded + heuristics | LLM-generated |
| **Ticketing** | Dry-run (simulated) | Live ServiceNow/Jira API calls |
| **Memory** | In-memory (lost on restart) | Redis (persistent) |
| **Confluence Integration** | Fallback mode | Live API calls |
| **Escalation** | Automated decision | AI + manual review queue |
| **Analytics** | Basic counts | Real-time dashboards |
| **Rate Limiting** | None | API-based throttling |
| **Auth** | None (demo) | Azure AD / OIDC |

---

## 16. QUICK WORKFLOW SUMMARY TABLE

| Workflow | Trigger | Steps | Duration | Output |
|----------|---------|-------|----------|--------|
| **Persona Detection** | First message | 1-2 | <100ms | Persona type + confidence |
| **Intent Detection** | Every message | 1-2 | <50ms | Intent + confidence |
| **RBAC Check** | Before action | 1 | <10ms | Allow/Deny decision |
| **Clarification Loop** | Low confidence | 2-3 | Variable | Higher confidence intent |
| **Agent Routing** | After intent | 1 | <100ms | Agent selected |
| **Triage Process** | Issue detected | 5-6 | 1-2s | Ticket payload + preview |
| **Ticket Creation** | User confirms | 1-2 | 0.5-1s | Ticket ID (DRY-xxx) |
| **Handoff Escalation** | Triggers met | 2-3 | <500ms | Context packaged |
| **Feedback Collection** | After response | 1-2 | Variable | Feedback recorded |
| **Analytics Update** | End of session | 1 | <100ms | Metrics updated |

---

## 17. USAGE EXAMPLES - Real Workflow Traces

### Example 1: Support Flow (Happy Path)
```
1. User: "I need help creating an application"
   → Confidence: 0.98 (support intent)
   → Agent: Support Agent
   → Status: HIGH CONFIDENCE

2. Agent: "What's the name and purpose?"
   → Waiting for form input...

3. User: "MyEnterpriseApp. Manage accounts."
   → Validation: PASS
   → Step: 1/5 complete

4. Agent: "Is it public or private?"
   → Waiting for form input...

5. User: "Private"
   → Check escalation triggers: 0 detected
   → Continue form...
```

### Example 2: Issue Triage (Escalation)
```
1. User: "Users seeing access denied logging in"
   → Confidence: 0.98 (triage intent)
   → Agent: Triage Agent
   → Status: HIGH CONFIDENCE

2. Triage: Issue=Access, Priority=P3, Team=Identity
   → Show preview to user

3. User: "yes, create ticket"
   → Create DRY-57f7f9f8
   → Display ticket info

4. Feedback: Not helpful
   → Record: negative feedback
   → Pattern: triage_flow

5. Executive Summary:
   → Problem: Access denied
   → Action: Classified as P3, created ticket
   → Next: Escalate to team lead
```

### Example 3: Low Confidence (Clarification Loop)
```
1. User: "I have a problem"
   → Confidence: 0.35 (unknown intent)
   → Status: LOW CONFIDENCE

2. Agent: "Are you looking for application guidance,
   documentation, or reporting an issue?"
   → Asking clarification...

3. User: [user provides more info]
   → Re-detect intent: IMPROVED
   → New confidence: 0.85
   → Route to appropriate agent
```

---

## 18. WORKFLOW COMPLEXITY INDICATORS

- **Simple Path**: Message → Intent → Response (2-3 steps)
- **Standard Path**: Message → Persona → Intent → RBAC → Agent → Response (5-6 steps)
- **Complex Path**: Message → Clarification → Intent → Agent → Escalation → Handoff (7-8 steps)
- **Full Path**: All of above + Ticket + Analytics + Feedback (9-10+ steps)

---

This document provides complete workflow details for architectural diagramming. Use these flows to create swimlane diagrams, flowcharts, or process maps in any diagramming tool.

