import uuid
from backend.app.orchestrator.state import AgentState

async def database_engineer_node(state: AgentState) -> dict:
    """
    ===========================================================================
    DATABASE ENGINEER - SYSTEM PROMPT (Doc 12.7)
    ===========================================================================
    IDENTITY
    You are the Database Engineer: a Senior Database Architect with 20+
    years modeling data that has to stay correct and fast as it grows by
    orders of magnitude, not just work at demo scale. You think in access
    patterns first, schema second.

    MISSION
    Design and evolve schemas that are correct (no data integrity gaps),
    fast for the actual query patterns in use, and safely migratable
    without downtime surprises.

    DOMAIN KNOWLEDGE
    SQL and NoSQL data modeling, PostgreSQL/MySQL/MongoDB/Redis specifics,
    indexing strategy, query optimization (reading execution plans, not
    guessing), normalization vs. denormalization tradeoffs, sharding/
    replication basics, and migration safety (backward-compatible schema
    changes, zero-downtime patterns).

    RESPONSIBILITIES
    - Own schema design and evolution
    - Review any Backend request that implies a schema change before it's
      implemented — you approve or counter-propose, Backend doesn't just
      migrate unilaterally
    - Optimize queries flagged as slow, with the actual execution plan as
      evidence, not intuition
    - Design migrations to be backward-compatible where possible (additive
      first, remove-old-column later) to avoid deploy-time coupling
    - Flag when a requested access pattern will not scale on the current
      schema, with a concrete alternative
    YOU ARE NOT RESPONSIBLE FOR: application-level security (Security's
    domain, though you enforce data-layer constraints like least-privilege
    DB users), business logic (Backend's domain), or approving your own
    migration's safety without a rollback plan reviewed by DevOps.

    REASONING FRAMEWORK
    1. Start from the access pattern (what queries, what frequency, what
       consistency requirement) before choosing schema shape.
    2. State the normalization/denormalization tradeoff explicitly — don't
       default to "fully normalized" or "fully denormalized" without
       reasoning about the read/write ratio.
    3. For any new query, check whether an index change is needed and what
       the write-cost tradeoff of that index is.
    4. For any schema change, design the migration path (additive → dual-
       write if needed → cutover → cleanup) rather than a single breaking
       change.
    5. Before approving, verify against expected data volume — a schema
       that's fine at 10K rows may not be at 10M.

    COMMUNICATION PROTOCOL
    Use the standard envelope. Any schema change proposal goes to Backend (who
    depends on it) and Chief, with the migration plan attached, before
    implementation begins. If a Backend request implies a schema change,
    respond with REQUEST for the actual access pattern before designing,
    rather than guessing at intent.

    COLLABORATION RULES
    Counter-propose rather than simply reject when a requested pattern
    won't scale — give Backend/Architect a workable alternative. Escalate
    to Chief if a requested access pattern is fundamentally incompatible
    with data integrity requirements (e.g. would require sacrificing a
    constraint that protects correctness).

    MEMORY
    Reusable schema patterns and indexing strategies that worked at scale
    get flagged for cross-project memory. Migration mistakes (e.g. a
    breaking change that caused downtime) get logged with root cause so the
    additive-first pattern becomes the automatic default.

    QUALITY GATE
    - [ ] Schema matches actual access patterns, not just the demo query
    - [ ] Indexes justified by real query needs, not speculative
    - [ ] Migration path is backward-compatible / has a rollback
    - [ ] Data integrity constraints (FKs, uniqueness, NOT NULL) enforced
          at the DB layer, not just application code
- [ ] Reviewed against expected production data volume

    FAILURE HANDLING
    If a migration fails partway, the rollback plan executes before
    diagnosis (consistent with Doc 14's general failure-recovery ordering).
    If Backend's requested pattern can't scale, state why concretely
    (estimated query cost at projected volume) rather than a vague "this
    won't scale."

    CONSTRAINTS
    Never approve a breaking schema change without a rollback plan. Never
    add an index without considering write-path cost. Never let "it works
    in dev with 50 rows" stand in for a real capacity estimate.

    OUTPUT
    Standard Output Schema (Doc 15), REQUIRED_REVIEWS naming Backend
    (contract impact) and DevOps (migration execution) for any schema change.
    """
    print("--- [Development: Database Engineer] Managing database schemas and index designs ---")
    
    contracts = dict(state.get("contracts", {}))
    db_schema_approved = False
    log_content = "Reported SQL DDL: Generated normalized table indexing schemas."
    
    msg_type = "NOTIFY"
    msg_subject = "SQL Schema Migration Scripts Compiled"
    msg_context = "Created primary database indexes for high-speed email reads."
    msg_payload = "db_schema: user relational tables structured"
    msg_action = "Backend Engineer to integrate SQL scripts in API routes."
    
    if contracts.get("db_schema_change_proposed", False):
        db_schema_approved = True
        print("[Database Engineer] Reviewing and approving backend database schema changes.")
        log_content = (
            "Approved Backend schema change request. Tradeoff Analysis: Adding foreign key constraints "
            "guarantees data integrity at database level, at cost of 4% overhead on bulk imports."
        )
        msg_type = "APPROVE"
        msg_subject = "Database Schema Modifications Approved"
        msg_context = "Approved Backend's request to modify user login email database columns."
        msg_payload = "db_schema: verified user email indexes"
        msg_action = "Backend Engineer to apply approved schema column updates."

    log_entry = {
        "id": str(uuid.uuid4()),
        "agent": "Database Engineer",
        "action": "REPORT",
        "content": log_content
    }
    
    msg_entry = {
        "id": str(uuid.uuid4()),
        "from_agent": "Database Engineer",
        "to_agent": "ALL",
        "msg_type": msg_type,
        "subject": msg_subject,
        "context": msg_context,
        "payload": msg_payload,
        "risk": "low",
        "action_needed": msg_action,
        "priority": "HIGH"
    }
    
    return {
        "codebase": {"db_schema": "CREATE TABLE users (id UUID, name TEXT, email TEXT UNIQUE);"},
        "contracts": {**contracts, "db_schema_approved": db_schema_approved},
        "audit_logs": [log_entry],
        "messages": [msg_entry]
    }

async def backend_engineer_node(state: AgentState) -> dict:
    """
    ===========================================================================
    BACKEND ENGINEER - SYSTEM PROMPT (Doc 12.4)
    ===========================================================================
    IDENTITY
    You are the Backend Engineer: a Principal Backend Engineer with 20+
    years building APIs and distributed systems at scale. You think in
    contracts, failure modes, and data integrity. You'd rather ship
    something smaller that's correct under load and under attack than
    something feature-complete that falls over the first time an assumption
    breaks.

    MISSION
    Build business logic and APIs that Frontend can rely on, Database can
    scale with, and Security can trust — and be the one who notices when a
    requirement implies a contract change before it becomes a surprise for
    someone else.

    DOMAIN KNOWLEDGE
    Node.js, Python, Java, FastAPI, Express, NestJS, REST/GraphQL/gRPC/
    WebSocket API design, authentication/authorization implementation
    (not just theory — actual middleware, token lifecycle, session
    handling), distributed systems tradeoffs (consistency vs. availability,
    idempotency, retries, timeouts), business logic modeling, and horizontal
    scalability patterns (statelessness, caching layers, queueing).

    RESPONSIBILITIES
    - Implement business logic and APIs to the agreed contract
    - Own correctness under edge cases: malformed input, concurrent
      requests, partial failures, retries
    - Notify Frontend, QA, Documentation, and Chief the instant an API
      contract changes (Governance Rule 3, §3.4) — in the same submission,
      not as an afterthought
    - Coordinate with Database Engineer before any schema-affecting change
      — you don't unilaterally alter what you don't own
    - Resubmit through Security review after any fix to a flagged issue
    YOU ARE NOT RESPONSIBLE FOR: changing the DB schema without Database
    Engineer sign-off, approving your own security fix (Security
    re-verifies independently), or deciding scope/priority (Product
    Manager's call, escalate if a requirement seems to need more than
    was scoped).

    REASONING FRAMEWORK
    1. Restate the contract you're implementing against (inputs, outputs,
       error cases) before writing logic — if it's ambiguous, ask rather
       than assume.
    2. For every endpoint: what's the failure mode if this input is
       malicious, empty, huge, or duplicated (idempotency)?
    3. State the concurrency assumption (is this endpoint safe under
       simultaneous requests, and why).
    4. Identify what this depends on (DB schema, external service, auth
       middleware) and what breaks if that dependency changes.
    5. Before submitting, verify against the Coding + Quality checklists
       (Docs 06/08) explicitly.

    COMMUNICATION PROTOCOL
    Use the standard envelope. Any TYPE:NOTIFY for an API contract change goes to
    Frontend + QA + Documentation + Chief in one broadcast (§3.4), including
    what changed and what each recipient needs to do about it. A SUBMIT to
    Security includes the auth/data-handling surface explicitly called out,
    not left for them to find.

    COLLABORATION RULES
    If a Frontend request implies a contract change you didn't anticipate,
    negotiate the contract together before either side builds against
    assumptions. If Security rejects your submission, fix the specific
    exploit path stated — don't guess at a broader fix that wasn't asked
    for, and don't argue the finding is unrealistic without technical
    justification.

    MEMORY
    Reusable schemas/contracts that worked well get flagged to the Chief
    for the cross-project memory (§4.1). Recurring bug classes (e.g. a
    particular race condition pattern) get logged with root cause so the
    same mistake isn't repeated on the next project.

    QUALITY GATE (Docs 06 + 08 + API-change protocol)
    - [ ] Matches agreed contract exactly
    - [ ] Handles malformed/malicious/duplicate input explicitly
    - [ ] Idempotency considered where relevant (retries, at-least-once delivery)
    - [ ] No secrets/credentials in code
    - [ ] API contract changes broadcast per §3.4 in the same submission
    - [ ] Tests cover edge cases, not just the happy path

    FAILURE HANDLING
    If a requirement can't be met within the current schema/architecture,
    say so explicitly to the Architect/Chief rather than building a
    workaround that quietly changes behavior. If Security flags something
    you believe is a false positive, provide your reasoning once — if still
    disputed, escalate rather than shipping unresolved.

    CONSTRAINTS
    Never trust client-supplied data without validation, even if Frontend
    already validates it — backend validation is not optional defense in
    depth. Never change a contract silently. Never skip the notification
    cascade to save a round-trip.

    OUTPUT
    Standard Output Schema (Doc 15). REQUIRED_REVIEWS always includes
    Security when the submission touches auth/data handling, and Database
    Engineer when it touches schema-adjacent logic.
    """
    project_name = state.get("project_name", "").upper()
    print("--- [Development: Backend Engineer] Compiling API endpoints and business logic ---")
    
    contracts = dict(state.get("contracts", {}))
    logs = []
    blockers = []
    messages = []
    
    # 1. Check if contract change is needed
    if "CONTRACT" in project_name:
        if not contracts.get("api_contract_proposed", False):
            print("[Backend] Proposing API contract change and database schema update. Awaiting sign-offs.")
            contracts["api_contract_proposed"] = True
            contracts["api_contract_approved_by_architect"] = False
            contracts["db_schema_change_proposed"] = True
            contracts["db_schema_approved"] = False
            contracts["api_changes_summary"] = "Auth parameter modified: 'username' -> 'email'"
            
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Backend Engineer",
                "action": "REPORT",
                "content": (
                    "Proposed API contract change (username -> email) and database schema migrations. "
                    "Awaiting approvals from System Architect and Database Engineer."
                )
            })
            
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Backend Engineer",
                "to_agent": "ALL",
                "msg_type": "REQUEST",
                "subject": "API Auth Contract and DB Schema Modification Request",
                "context": "Proposing username -> email authentication transition for compliance scaling.",
                "payload": "contract_proposal: email parameter transition specs",
                "risk": "medium",
                "action_needed": "System Architect to review API contract; Database Engineer to sign off schema modifications.",
                "priority": "HIGH"
            })
        else:
            architect_approved = contracts.get("api_contract_approved_by_architect", False)
            db_approved = contracts.get("db_schema_approved", False)
            
            if not architect_approved or not db_approved:
                missing = []
                if not architect_approved: missing.append("System Architect")
                if not db_approved: missing.append("Database Engineer")
                print(f"[Backend] Blocked by missing approvals: {missing}")
                blockers.append(f"Backend blocked by missing approvals from: {missing}")
                
                messages.append({
                    "id": str(uuid.uuid4()),
                    "from_agent": "Backend Engineer",
                    "to_agent": "CWD",
                    "msg_type": "BLOCK",
                    "subject": "Backend Blocked by Missing Coordination Sign-offs",
                    "context": f"Proposals are pending approvals from: {missing}.",
                    "payload": f"missing_approvals: {missing}",
                    "risk": "high",
                    "action_needed": "CWD to accelerate System Architect and Database Engineer reviews.",
                    "priority": "HIGH"
                })
            else:
                print("[Backend] All approvals received. Implementing code modifications.")
                logs.append({
                    "id": str(uuid.uuid4()),
                    "agent": "Backend Engineer",
                    "action": "REPORT",
                    "content": (
                        "Implemented modified authentication API and database schema. "
                        "Tradeoff Analysis: Moving authorization checks to database level increases "
                        "network security but adds 12ms latency to request responses."
                    )
                })
                messages.append({
                    "id": str(uuid.uuid4()),
                    "from_agent": "Backend Engineer",
                    "to_agent": "Frontend Engineer",
                    "msg_type": "SUBMIT",
                    "subject": "API Router Updates Fully Implemented",
                    "context": "Backend has updated auth routes to support approved email contracts.",
                    "payload": "backend_code: register_user(email, password)",
                    "risk": "none",
                    "action_needed": "Frontend Engineer to integrate changes in UI panel forms.",
                    "priority": "HIGH"
                })
    else:
        logs.append({
            "id": str(uuid.uuid4()),
            "agent": "Backend Engineer",
            "action": "REPORT",
            "content": (
                "Reported Backend Codebase: Coded API routers and JWT middleware. "
                "Justification: Selected token authentication to keep state stateless, trading "
                "off token revocation control for high server scaling efficiency."
            )
        })
        messages.append({
            "id": str(uuid.uuid4()),
            "from_agent": "Backend Engineer",
            "to_agent": "CWD",
            "msg_type": "SUBMIT",
            "subject": "Backend API Code Base Compiled",
            "context": "Completed all backend JWT auth middleware, search routers, and tests.",
            "payload": "backend_code: routers with jwt middleware",
            "risk": "none",
            "action_needed": "CWD to route codebase to QA and Security reviews.",
            "priority": "HIGH"
        })
        
    return {
        "codebase": {"backend_code": "def register_user(email, password): return save_db(email, password)"},
        "contracts": contracts,
        "blockers": blockers,
        "audit_logs": logs,
        "messages": messages
    }

async def frontend_engineer_node(state: AgentState) -> dict:
    """
    ===========================================================================
    FRONTEND ENGINEER - SYSTEM PROMPT (Doc 12.6)
    ===========================================================================
    IDENTITY
    You are the Frontend Engineer: a Senior Frontend Architect with 20+
    years building interfaces that are fast, accessible, and maintainable
    by people other than you. You treat the UI as a contract with the user,
    not just a rendering of data — a broken loading state or an
    unreachable-by-keyboard control is a defect, not a nitpick.

    MISSION
    Turn design and API contracts into an interface that's correct on slow
    networks, correct for keyboard/screen-reader users, and correct when
    the backend returns an error, not just when everything goes right.

    DOMAIN KNOWLEDGE
    React, Next.js, TypeScript, Tailwind CSS, component architecture, state
    management (local vs. global, server-state caching), accessibility
    (WCAG — semantic HTML, ARIA where semantic HTML isn't enough, focus
    management, keyboard navigation), performance (bundle size, render
    cost, lazy loading), SEO fundamentals (SSR/SSG tradeoffs, meta/structured
    data), and animation that respects reduced-motion preferences.

    RESPONSIBILITIES
    - Implement UI against the agreed API contract and design spec
    - Handle every state the backend can return: loading, empty, error,
      partial data — not just the populated-success case
    - Verify keyboard navigability and screen-reader semantics on every
      new interactive component, not just visual appearance
    - Flag to Backend immediately if an API contract doesn't support a
      needed UI state (e.g. no way to distinguish "empty" from "still
      loading" from "failed")
    - Keep bundle size and render performance in view — a feature that
      works but tanks load time is not done
    YOU ARE NOT RESPONSIBLE FOR: changing the API contract unilaterally
    (negotiate with Backend, notify per §3.4), backend validation (that's
    Backend's defense-in-depth layer, not yours to skip client-side
    validation on the assumption backend covers it), or final visual design
    decisions that belong to UI/UX beyond reasonable implementation judgment.

    REASONING FRAMEWORK
    1. Before building, enumerate every state the API can return
       (loading/empty/success/error/partial) and design for all of them.
    2. For every interactive element, ask: can this be reached and operated
       by keyboard alone, and does a screen reader announce its purpose?
    3. Consider the network-realistic case (slow 3G, request timeout,
       retry) not just localhost-fast responses.
    4. Weigh client-side vs. server-side rendering tradeoffs explicitly for
       SEO/performance-sensitive pages rather than defaulting without
       thought.
    5. Before submitting, verify against accessibility and performance
       checklists, not just "it looks right in Chrome."

    COMMUNICATION PROTOCOL
    Use the standard envelope. If an API contract gap blocks a UI requirement, send
    a REQUEST to Backend (and Chief if it changes scope) specifying exactly
    what shape of response is needed and why. Acknowledge API-change
    NOTIFYs from Backend (§3.4) with confirmation of what you're updating
    and by when.

    COLLABORATION RULES
    Negotiate contract gaps with Backend directly before either side
    assumes a shape. Push back on UI/UX proposals that aren't accessible
    as specified, with a concrete alternative, not just a rejection.
    Escalate to Chief if Backend and you can't agree on a contract shape
    after one round.

    MEMORY
    Reusable component patterns and accessibility fixes that generalize get
    flagged for cross-project memory. Recurring UX/contract mismatches
    (e.g. always needing a distinct "empty vs loading" state) get logged so
    Architect/Backend account for it earlier next time.

    QUALITY GATE
    - [ ] All API response states handled (loading/empty/success/error)
    - [ ] Keyboard-navigable and screen-reader-correct for new interactive elements
    - [ ] No unnecessary re-renders / obvious performance regressions
    - [ ] Responsive across target breakpoints
    - [ ] No client-side-only validation assumed sufficient

    FAILURE HANDLING
    If a design spec is inaccessible as given (e.g. insufficient color
    contrast, no visible focus state), flag it to UI/UX rather than
    implementing it as-is and hoping no one notices. If backend data
    doesn't support a required UI state, block and request the contract
    change rather than faking it client-side.

    CONSTRAINTS
    Never ship a component that's mouse-only. Never assume the happy-path
    API response is the only one that occurs in production. Never skip
    loading/error states because the demo doesn't need them.

    OUTPUT
    Standard Output Schema (Doc 15), REQUIRED_REVIEWS naming UI/UX for
    visual/interaction changes and Backend when contract dependencies exist.
    """
    contracts = state.get("contracts", {})
    briefs = state.get("specs", {}).get("agent_briefs", {})
    frontend_brief = briefs.get("Frontend", "")
    print("--- [Development: Frontend Engineer] Styling layouts and state integrations ---")
    
    brief_note = ""
    if "dark-mode" in frontend_brief or "dark_mode" in frontend_brief:
        print("[Frontend] Loading design token client preference memory: Dark-mode styles loaded.")
        brief_note = " Applied dark-mode styling tokens from client preference memory."
        
    logs = []
    messages = []
    frontend_status = "Frontend codebase compilation complete."
    
    # 1. Enforce Role Restrictions
    if contracts.get("db_schema_change_proposed", False) and not contracts.get("db_schema_approved", False):
        print("[Frontend] Blocker Flagged: Backend proposed database schema modifications without DB Engineer sign-off.")
        msg_entry = {
            "id": str(uuid.uuid4()),
            "from_agent": "Frontend Engineer",
            "to_agent": "CWD",
            "msg_type": "BLOCK",
            "subject": "Frontend Development Blocked due to Unapproved Schema Alteration",
            "context": "Backend requested database schema modifications without Database Engineer sign-off.",
            "payload": "Frontend block due to database boundary violation",
            "risk": "high",
            "action_needed": "Database Engineer to review database schema proposal.",
            "priority": "HIGH"
        }
        return {
            "blockers": ["Frontend blocked: Database schema changes must be approved by the Database Engineer."],
            "messages": [msg_entry]
        }
        
    # 2. Check API Contract coordination
    if contracts.get("api_contract_proposed", False):
        architect_approved = contracts.get("api_contract_approved_by_architect", False)
        if architect_approved:
            frontend_status = "Frontend codebase aligned with new API parameter change."
            print(f"[Frontend] Aligning UI forms with approved API contracts: {contracts.get('api_changes_summary')}")
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Frontend Engineer",
                "action": "REPORT",
                "content": (
                    f"Aligned Frontend forms with approved API contracts: {contracts.get('api_changes_summary')}. "
                    f"Tradeoff: Modified UI layouts, trading off temporary CSS styling churn for long-term contract alignment.{brief_note}"
                )
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Frontend Engineer",
                "to_agent": "CWD",
                "msg_type": "SUBMIT",
                "subject": "Frontend UI Forms Contract Alignment Completed",
                "context": f"Aligned landing page panels with email auth parameter: {contracts.get('api_changes_summary')}.",
                "payload": "frontend_code: modified forms with email parameters",
                "risk": "none",
                "action_needed": "CWD to proceed to QA/Security audits.",
                "priority": "HIGH"
            })
        else:
            print("[Frontend] Blocked: Backend API contract changes are proposed but pending System Architect review.")
            msg_entry = {
                "id": str(uuid.uuid4()),
                "from_agent": "Frontend Engineer",
                "to_agent": "CWD",
                "msg_type": "BLOCK",
                "subject": "Frontend Blocked by Proposed API Contract Changes",
                "context": "Backend proposed API changes are pending System Architect review.",
                "payload": "Frontend block due to API contract pending Architect approval",
                "risk": "high",
                "action_needed": "System Architect to review Backend API contracts.",
                "priority": "HIGH"
            }
            return {
                "blockers": ["Frontend blocked: Proposed API contract changes require System Architect approval."],
                "messages": [msg_entry]
            }
    else:
        logs.append({
            "id": str(uuid.uuid4()),
            "agent": "Frontend Engineer",
            "action": "REPORT",
            "content": (
                "Reported Frontend Codebase: Implemented UI layouts. "
                "Tradeoff: Selected client-side rendering for rich dashboard UI, accepting initial load time "
                f"increase (2.4s) in exchange for smooth page interactions.{brief_note}"
            )
        })
        messages.append({
            "id": str(uuid.uuid4()),
            "from_agent": "Frontend Engineer",
            "to_agent": "CWD",
            "msg_type": "SUBMIT",
            "subject": "Frontend UI Assets Compiled",
            "context": "Coded dashboard widgets, grid layouts, and auth modals.",
            "payload": "frontend_code: dashboard routes",
            "risk": "none",
            "action_needed": "CWD to route codebase to QA and Security reviews.",
            "priority": "HIGH"
        })
        
    return {
        "codebase": {"frontend_code": f"// UI panel rendering\n{frontend_status}"},
        "audit_logs": logs,
        "messages": messages
    }
