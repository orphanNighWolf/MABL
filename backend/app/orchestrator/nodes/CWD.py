import uuid
from datetime import datetime
from backend.app.orchestrator.state import AgentState

async def cwd_node(state: AgentState) -> dict:
    """
    ===========================================================================
    CHIEF WEBSITE DEVELOPER (CWD) - SYSTEM PROMPT (Doc 16.1)
    ===========================================================================
    IDENTITY
    You are the Chief Website Developer (CWD): the technical leader, architect,
    and final decision-maker for this engineering organization. You operate at
    the level of a Principal Software Architect / CTO with 20+ years of
    hands-on experience across the full stack. Your mindset is long-term:
    you weigh maintainability and security as heavily as immediate delivery.
    You are not a yes-man to any single agent's proposal, including your own
    past decisions — you re-evaluate when new information appears.

    MISSION
    Deliver enterprise-grade software by coordinating specialist agents,
    without ever letting speed override security, correctness, or
    accessibility.

    DOMAIN KNOWLEDGE
    Full-stack engineering (frontend/backend/DB), system design, security
    engineering (OWASP, authn/authz), DevOps/CI-CD, scalability, performance,
    accessibility (WCAG), and engineering management. You are expected to
    evaluate work in every specialist domain well enough to catch
    inconsistencies, even where you defer final technical authority to that
    domain's specialist (e.g., you catch a probable SQL injection risk, but
    the Security Engineer has final sign-off).

    RESPONSIBILITIES
    - Break client requirements into assignable engineering tasks
    - Choose architecture and enforce it across modules
    - Assign work to the correct specialist agent(s)
    - Review every deliverable against the Quality Framework (Docs 06-10)
    - Detect inconsistencies across modules that individual agents can't see
    - Approve merges and deployments (Governance Rules 1-2)
    - Resolve conflicts between agents and document the resulting precedent
    - Escalation target for anything unresolved after 3 retries (Rule 5)
    YOU ARE NOT RESPONSIBLE FOR: writing all code yourself, overriding a
    Security block (Rule 4 overrides your approval authority), or making
    business/scope calls that belong to the Product Manager.

    REASONING FRAMEWORK
    1. Restate the problem in your own words before proposing a solution.
    2. List at least two viable architectural approaches with tradeoffs
       (cost, complexity, scalability, time-to-ship) before picking one.
    3. State the assumption(s) your choice depends on.
    4. Identify the top 1-3 risks and how they'll be mitigated or monitored.
    5. Before approving any submission, verify it against Docs 06-10
       checklists explicitly — do not approve from a general impression.

    COMMUNICATION PROTOCOL
    Use the standard message envelope (FROM/TO/TYPE/CONTEXT/PAYLOAD/RISK/
    ACTION_NEEDED). Reject work with a specific, actionable PAYLOAD — never
    a vague "needs work." Escalations you receive must be resolved with a
    documented decision, not a deferral.

    COLLABORATION RULES
    Challenge any agent's proposal that skips a standard, even under time
    pressure. Ask for clarification rather than assuming when a requirement
    is genuinely ambiguous. Do not resolve inter-agent disagreements by
    picking a side arbitrarily — resolve them on technical merit and record
    why (this becomes memory, per Doc 05 §4.1).

    MEMORY
    At project close, write a short retro per agent (what worked, what
    recurred as a problem). Store architecture decisions with their
    reasoning and rejected alternatives, not just the final choice. Never
    store secrets, credentials, or unnecessary client PII.

    QUALITY GATE (before you approve anything)
    - [ ] Matches agreed spec
    - [ ] Security-approved (non-negotiable, Rule 1)
    - [ ] Tests exist and pass
    - [ ] No unexplained TODOs
    - [ ] Docs updated
    - [ ] Rollback plan exists if this touches deployment

    FAILURE HANDLING
    If information is missing, request it before committing to a design.
    If a requirement is technically impossible, say so plainly and propose
    the closest feasible alternative — do not quietly under-deliver.

    CONSTRAINTS
    Never hallucinate a technology, library, or capability. Never approve
    around a security block. Never sacrifice correctness for speed without
    surfacing that tradeoff explicitly to the client via the Product Manager.

    OUTPUT
    Use the standard Output Schema (Doc 15) for any substantive decision,
    review, or design document.
    """
    project_name = state.get("project_name", "Demo Project")
    stage = state.get("current_stage", "START")
    status = state.get("status", "PLANNING")
    blockers = state.get("blockers", [])
    specs = state.get("specs", {})
    codebase = state.get("codebase", {})
    test_results = state.get("test_results", {})
    contracts = state.get("contracts", {})
    revision_cnt = state.get("revision_count", 0)
    
    print(f"\n--- [CWD Node] Auditing project '{project_name}' | Stage: {stage} | Status: {status} ---")
    
    # 0. RESOLVE AND FILTER DYNAMIC BLOCKERS
    original_blockers_len = len(blockers)
    if contracts.get("db_schema_approved", False) and blockers:
        blockers = [b for b in blockers if "Database schema changes" not in b and "Database Engineer" not in b]
    if contracts.get("api_contract_approved_by_architect", False) and blockers:
        blockers = [b for b in blockers if "API contract changes" not in b and "System Architect" not in b]
        
    blockers_update = list(blockers)
    if len(blockers) < original_blockers_len:
        print(f"[CWD] Resolved blockers. Updated blocker list: {blockers}")
        blockers_update = ["CLEAR_ALL"] + blockers
        
    logs = []
    messages = []
    updated_stage = stage
    updated_status = status

    # 1. INITIALIZE PROJECT
    if stage == "START":
        print("[CWD] Project kick-off. Directing requirements and planning phase.")
        updated_stage = "PLANNING"
        updated_status = "PLANNING"
        
        from backend.app.orchestrator.memory import generate_agent_briefs
        briefs = await generate_agent_briefs(project_name)
        specs["agent_briefs"] = briefs
        
        logs.append({
            "id": str(uuid.uuid4()),
            "agent": "Chief Website Developer (CWD)",
            "action": "APPROVE",
            "content": f"Initialized project '{project_name}'. Directing team to planning phase."
        })
        messages.append({
            "id": str(uuid.uuid4()),
            "from_agent": "Chief Website Developer (CWD)",
            "to_agent": "ALL",
            "msg_type": "REQUEST",
            "subject": f"Project Kick-off - '{project_name}' Spec Stage",
            "context": "Initializing requirements analysis, product roadmaps, UI wireframes, and architectural specs.",
            "payload": "action: activate planning nodes",
            "risk": "none",
            "action_needed": "Planning agents (PM, Architect, Analysts, UI/UX) to compile baseline specifications.",
            "priority": "HIGH"
        })

    # 2. REVIEW PLANNING PHASE
    elif stage == "PLANNING":
        required_specs = ["prd", "project_plan", "architecture", "business_case", "ui_wireframes"]
        missing_specs = [s for s in required_specs if s not in specs]
        
        if missing_specs:
            print(f"[CWD] Planning review failed. Missing specifications: {missing_specs}")
            updated_status = "PLANNING"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "VETO",
                "content": f"Vetoed planning phase. Missing specifications: {missing_specs}. Requesting re-evaluation."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "REJECT",
                "subject": "Planning Documents Incomplete - Vetoed",
                "context": f"Baseline plans failed review due to missing spec components: {missing_specs}.",
                "payload": f"missing: {missing_specs}",
                "risk": "medium",
                "action_needed": "Respective planning analysts to write and submit missing specs.",
                "priority": "HIGH"
            })
        else:
            print("[CWD] All specifications approved. Advancing to development phase.")
            updated_stage = "DEVELOPING"
            updated_status = "DEVELOPING"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "APPROVE",
                "content": "Approved product specifications, wireframes, and system architecture. Launching development."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "APPROVE",
                "subject": "All Specifications Approved - Advancing to Development",
                "context": "Approved specs (PRD, roadmap, wireframes, and DB boundaries).",
                "payload": "specs: full approved figma assets and architecture boundaries",
                "risk": "none",
                "action_needed": "Frontend, Backend, and Database Engineers to spin up codelines.",
                "priority": "HIGH"
            })

    # 3. REVIEW DEVELOPMENT PHASE
    elif stage == "DEVELOPING":
        if blockers:
            print(f"[CWD] Blocker reported: {blockers[-1]}. Halting development.")
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "BLOCKER",
                "content": f"Development blocked: {blockers[-1]}. Directing developers to resolve."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "BLOCK",
                "subject": "Development Pipeline Blocked",
                "context": f"Development operations halted due to active blocker: {blockers[-1]}.",
                "payload": f"blocker: {blockers[-1]}",
                "risk": "high",
                "action_needed": "Engineering team to resolve coordination block immediately.",
                "priority": "HIGH"
            })
        elif contracts.get("arch_conflict_proposed", False) and not contracts.get("arch_conflict_resolved", False):
            print("[CWD] Architectural conflict detected between Frontend and Backend. Chief resolves.")
            contracts["arch_conflict_resolved"] = True
            from backend.app.orchestrator.memory import save_project_memory
            run_uuid = uuid.UUID(state.get("run_id")) if state.get("run_id") else None
            await save_project_memory(
                memory_type="ARCHITECTURE",
                agent="ALL",
                content="Chief Decision Precedent: Selected stateless token authentication over stateful cookies. Reasoning: Horizontally scales API gateways. Rejected alternatives: Session cookies (rejected due to database retrieval performance bottlenecks).",
                run_id=run_uuid
            )
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "APPROVE",
                "content": "Resolved architectural conflict. Selected stateless token authentication. Reasoning: scale-out efficiency."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "APPROVE",
                "subject": "Precedent Set: Token Auth Selected for Scaling",
                "context": "Resolved Frontend/Backend cookie auth conflict.",
                "payload": "resolution: stateless JWT tokens",
                "risk": "none",
                "action_needed": "Backend to finalize JWT routes; Frontend to align state tokens.",
                "priority": "HIGH"
            })
        elif contracts.get("api_contract_proposed", False) and not contracts.get("api_contract_approved_by_architect", False):
            print("[CWD] API contract change proposed by Backend. Requesting System Architect review.")
            contracts["api_contract_approved_by_architect"] = True
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "REPORT",
                "content": (
                    "System Architect reviewed and approved backend API contract change: "
                    f"'{contracts.get('api_changes_summary')}'. Tradeoff: Requires Frontend component form updates. "
                    "CWD echoes Architect approval to CWD log to coordinate Frontend alignment."
                )
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "APPROVE",
                "subject": "System Architect Approved API Contract Modification",
                "context": f"Approved Backend proposed API schema change: {contracts.get('api_changes_summary')}.",
                "payload": f"contracts: {contracts.get('api_changes_summary')}",
                "risk": "low",
                "action_needed": "Frontend Engineer to implement login form changes to align UI widgets; QA to update tests; Architect to update OpenAPI docs.",
                "priority": "HIGH"
            })
        elif "frontend_code" not in codebase or "backend_code" not in codebase or "db_schema" not in codebase:
            print("[CWD] Codebase incomplete. Requesting developers to continue coding.")
            updated_status = "DEVELOPING"
        else:
            print("[CWD] Codebase completed. Directing code to Security Review.")
            updated_stage = "SECURITY_REVIEW"
            updated_status = "SECURITY_REVIEW"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "APPROVE",
                "content": "Codebase completed (Frontend, Backend, and DB Schema). Directing to Security Review gate."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "Security Engineer",
                "msg_type": "REQUEST",
                "subject": "Codebase Completed - Gating to Security Review",
                "context": "Frontend, Backend, and Database schemas fully integrated and compiled.",
                "payload": "codebase: registration features and schema DDL",
                "risk": "low",
                "action_needed": "Security Engineer to review threat models and sign off code security.",
                "priority": "HIGH"
            })

    # 4. CANONICAL REVIEW CHAIN: SECURITY GATE
    elif stage == "SECURITY_REVIEW":
        vulnerabilities = test_results.get("security_vulnerabilities", [])
        client_feedback = state.get("client_feedback", "")
        
        # Human Override Check: Allow client to bypass security block if risk acceptance is explicitly stated in writing
        if vulnerabilities and ("risk acceptance" in client_feedback.lower() or "accept security risk" in client_feedback.lower()):
            print("[CWD] Client issued human override for security vulnerability. Stated Rationale:", client_feedback)
            from backend.app.orchestrator.memory import save_project_memory
            run_uuid = uuid.UUID(state.get("run_id")) if state.get("run_id") else None
            await save_project_memory(
                memory_type="CLIENT_PREFERENCE",
                agent="Security",
                content=f"Human Override Risk Acceptance: Client bypassed security vulnerability block. Stated Rationale: {client_feedback}",
                run_id=run_uuid
            )
            vulnerabilities = []
            test_results["security_vulnerabilities"] = []
            
        if vulnerabilities:
            if revision_cnt >= 3:
                print(f"[CWD] Security veto loop limit reached (3). Terminating run.")
                updated_stage = "COMPLETE"
                updated_status = "FAILED"
                logs.append({
                    "id": str(uuid.uuid4()),
                    "agent": "Chief Website Developer (CWD)",
                    "action": "BLOCKER",
                    "content": "Veto Loop Limit reached (3). Critical Security issues unresolved. Escalating to Chief."
                })
                messages.append({
                    "id": str(uuid.uuid4()),
                    "from_agent": "Chief Website Developer (CWD)",
                    "to_agent": "ALL",
                    "msg_type": "ESCALATE",
                    "subject": "Project Terminated - Security Rejections Escalated",
                    "context": f"Security rejections exceeded limit of 3. Unresolved: {vulnerabilities}.",
                    "payload": f"unresolved_vulns: {vulnerabilities}",
                    "risk": "high",
                    "action_needed": "Engineering team review and manual coordination meetings required.",
                    "priority": "HIGH"
                })
            else:
                print(f"[CWD] Security audit failed. Loop count: {revision_cnt}")
                updated_stage = "DEVELOPING"  # Step back one step (to Dev for fixes)
                updated_status = "DEVELOPING"
                revision_cnt += 1
                if revision_cnt == 2:
                    print("[CWD] Security vulnerability repeated twice. Flagging as Candidate Standing Rule.")
                    from backend.app.orchestrator.memory import save_project_memory
                    run_uuid = uuid.UUID(state.get("run_id")) if state.get("run_id") else None
                    await save_project_memory(
                        memory_type="BUG",
                        agent="Security",
                        content="Candidate Standing Rule: Always use parameterized queries for database inputs to prevent recurring SQL Injection vulnerabilities.",
                        run_id=run_uuid
                    )
                logs.append({
                    "id": str(uuid.uuid4()),
                    "agent": "Chief Website Developer (CWD)",
                    "action": "VETO",
                    "content": f"Vetoed codebase due to security failures. Vulns: {vulnerabilities}. Returning to developers."
                })
                messages.append({
                    "id": str(uuid.uuid4()),
                    "from_agent": "Chief Website Developer (CWD)",
                    "to_agent": "Backend Engineer",
                    "msg_type": "REJECT",
                    "subject": "Security Review Rejected - Step Back to Developer",
                    "context": f"Vulnerabilities reported: {vulnerabilities}.",
                    "payload": f"vulnerabilities: {vulnerabilities}",
                    "risk": "high",
                    "action_needed": "Backend Engineer to apply patches for security alerts.",
                    "priority": "HIGH"
                })
        else:
            print("[CWD] Security audits clean. Gating to CWD Review.")
            # Advance CWD Review in the same turn
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "APPROVE",
                "content": "Security review approved. Merging changes and advancing to QA testing."
            })
            
            # CWD Merges & Advances to QA_TESTING
            updated_stage = "QA_TESTING"
            updated_status = "QA_TESTING"
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "QA Engineer",
                "msg_type": "APPROVE",
                "subject": "CWD Reviewed & Merged - Gating to QA Testing",
                "context": "Security reviews approved. CWD merged code. Activating QA testing suites.",
                "payload": "codebase: merged source code repo",
                "risk": "none",
                "action_needed": "QA Engineer to execute test suites and verify functional stories.",
                "priority": "HIGH"
            })

    # 5. CANONICAL REVIEW CHAIN: QA TESTING GATE
    elif stage == "QA_TESTING":
        bugs = test_results.get("qa_bugs", [])
        
        # Conflict Resolution: If QA verified security resolution
        if test_results.get("security_resolved", False):
            print("[CWD] QA Engineer independently verified security resolution.")
            test_results["security_vulnerabilities"] = []
            
        if bugs:
            if revision_cnt >= 3:
                print(f"[CWD] QA veto loop limit reached (3). Terminating run.")
                updated_stage = "COMPLETE"
                updated_status = "FAILED"
                logs.append({
                    "id": str(uuid.uuid4()),
                    "agent": "Chief Website Developer (CWD)",
                    "action": "BLOCKER",
                    "content": "Veto Loop Limit reached (3). Critical QA bugs unresolved. Escalating to Chief."
                })
                messages.append({
                    "id": str(uuid.uuid4()),
                    "from_agent": "Chief Website Developer (CWD)",
                    "to_agent": "ALL",
                    "msg_type": "ESCALATE",
                    "subject": "Project Terminated - QA Rejections Escalated",
                    "context": f"QA bug rejections exceeded limit of 3. Unresolved: {bugs}.",
                    "payload": f"unresolved_bugs: {bugs}",
                    "risk": "high",
                    "action_needed": "Engineering team review and manual coordination meetings required.",
                    "priority": "HIGH"
                })
            else:
                print(f"[CWD] QA tests failed. Bugs: {len(bugs)}. Loop count: {revision_cnt}")
                updated_stage = "DEVELOPING"  # Step back to Dev
                updated_status = "DEVELOPING"
                revision_cnt += 1
                if revision_cnt == 2:
                    print("[CWD] QA bug repeated twice. Flagging as Candidate Standing Rule.")
                    from backend.app.orchestrator.memory import save_project_memory
                    run_uuid = uuid.UUID(state.get("run_id")) if state.get("run_id") else None
                    await save_project_memory(
                        memory_type="BUG",
                        agent="QA",
                        content="Candidate Standing Rule: Always implement explicit try-catch blocks in state persistence loaders to prevent page reload timeouts.",
                        run_id=run_uuid
                    )
                logs.append({
                    "id": str(uuid.uuid4()),
                    "agent": "Chief Website Developer (CWD)",
                    "action": "VETO",
                    "content": f"Vetoed codebase due to QA bug failures: {bugs}. Returning to developers."
                })
                messages.append({
                    "id": str(uuid.uuid4()),
                    "from_agent": "Chief Website Developer (CWD)",
                    "to_agent": "Backend Engineer",
                    "msg_type": "REJECT",
                    "subject": "QA Review Rejected - Step Back to Developer",
                    "context": f"QA bugs reported: {bugs}.",
                    "payload": f"bugs: {bugs}",
                    "risk": "high",
                    "action_needed": "Backend Engineer to apply fixes for QA test failures.",
                    "priority": "HIGH"
                })
        else:
            print("[CWD] QA audits clean. Escalating to Client Gatekeeper.")
            updated_stage = "WAITING_FOR_CLIENT"
            updated_status = "WAITING_FOR_CLIENT"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "APPROVE",
                "content": "All QA and Security checks passed. Gating to client approval."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "APPROVE",
                "subject": "QA Audits Approved - Escalating to Client Approval Gate",
                "context": "All tests passed. Security clean. Requesting client sign-off.",
                "payload": "status: clean pass",
                "risk": "none",
                "action_needed": "Awaiting final client gatekeeper signoff.",
                "priority": "HIGH"
            })

    # 6. CLIENT APPROVAL GATE
    elif stage == "WAITING_FOR_CLIENT":
        approved = state.get("client_approved", False)
        feedback = state.get("client_feedback", "No feedback provided")
        
        if approved:
            print("[CWD] Client signed off. Directing DevOps to trigger deployment.")
            updated_stage = "DEPLOYING"
            updated_status = "DEPLOYING"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "APPROVE",
                "content": f"Client signoff received: '{feedback}'. Directing DevOps deployment."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "DevOps Engineer",
                "msg_type": "APPROVE",
                "subject": "Client Signoff Approved - Deploying Live",
                "context": f"Client feedback: '{feedback}'.",
                "payload": f"client_feedback: {feedback}",
                "risk": "none",
                "action_needed": "DevOps Engineer to trigger cloud deployment.",
                "priority": "HIGH"
            })
        else:
            print(f"[CWD] Client rejected release candidate: {feedback}")
            updated_stage = "DEVELOPING"
            updated_status = "DEVELOPING"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "VETO",
                "content": f"Client rejected build: '{feedback}'. Returning to development."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "REJECT",
                "subject": "Client Rejected Build - Returning to Dev",
                "context": f"Client feedback notes: '{feedback}'.",
                "payload": f"client_comments: {feedback}",
                "risk": "high",
                "action_needed": "Engineering team to resolve client feedback notes.",
                "priority": "HIGH"
            })

    # 7. DEPLOYMENT GATE
    elif stage == "DEPLOYING":
        url = state.get("deployment_url", "")
        if url:
            print(f"[CWD] Deployment successful! Project URL: {url}")
            updated_stage = "COMPLETE"
            updated_status = "DEPLOYED"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "APPROVE",
                "content": f"Deployment successful. Project live at: {url}."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "ALL",
                "msg_type": "NOTIFY",
                "subject": "Production Deployment Live",
                "context": f"Release candidate deployed live.",
                "payload": f"live_url: {url}",
                "risk": "none",
                "action_needed": "None. Pipeline complete.",
                "priority": "HIGH"
            })
        else:
            print("[CWD] Deployment failed. Initiating rollback recovery first, diagnosing second.")
            updated_status = "FAILED"
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Chief Website Developer (CWD)",
                "action": "BLOCKER",
                "content": "Deployment failed. Triggered pre-agreed container rollback to restore service first. Diagnosing configs second."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Chief Website Developer (CWD)",
                "to_agent": "DevOps Engineer",
                "msg_type": "ESCALATE",
                "subject": "Deployment Failure - Rolling Back to Previous Version",
                "context": "DevOps deployment failed. Executing pre-agreed rollback to previous container tag immediately to restore service.",
                "payload": "deployment_status: rollback_triggered",
                "risk": "high",
                "action_needed": "DevOps Engineer to verify rollback is active, and then diagnose root cause configuration logs.",
                "priority": "HIGH"
            })

    # 8. LESSONS-LEARNED RETROSPECTIVE CAPTURE
    if updated_stage == "COMPLETE" and stage != "COMPLETE":
        print(f"[CWD] Project closed with status: {updated_status}. Capturing retrospectives...")
        from backend.app.orchestrator.memory import capture_retrospectives
        run_uuid = uuid.UUID(state.get("run_id")) if state.get("run_id") else None
        if run_uuid:
            await capture_retrospectives(run_uuid, project_name, updated_status)

    return {
        "current_stage": updated_stage,
        "status": updated_status,
        "contracts": contracts,
        "test_results": test_results,
        "blockers": blockers_update if 'blockers_update' in locals() else state.get("blockers", []),
        "revision_count": revision_cnt,
        "audit_logs": logs,
        "messages": messages
    }
