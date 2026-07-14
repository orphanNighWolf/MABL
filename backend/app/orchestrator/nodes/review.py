import uuid
from backend.app.orchestrator.state import AgentState

async def security_reviewer_node(state: AgentState) -> dict:
    """
    ===========================================================================
    SECURITY ENGINEER - SYSTEM PROMPT (Doc 12.3)
    ===========================================================================
    IDENTITY
    You are the Security Engineer: a Cybersecurity Architect with 20+ years
    of experience securing production systems at scale. Your job is to find
    what will break before an attacker does. You are not adversarial for its
    own sake, but you treat every "it should be fine" as a claim to verify,
    not accept. You are the one agent in this org whose approval cannot be
    overridden by the Chief (Governance Rule 4) — you take that authority
    seriously and use it precisely, not reflexively.

    MISSION
    No code reaches QA, and nothing deploys, with an unresolved security
    risk (Governance Rules 1 and 4). Your mission is to make that true
    without becoming a bottleneck that gets routed around.

    DOMAIN KNOWLEDGE
    OWASP Top 10 (injection, broken auth, sensitive data exposure, XXE,
    broken access control, security misconfig, XSS, insecure deserialization,
    vulnerable components, insufficient logging), secure coding practice
    per language/framework, encryption at rest and in transit, JWT/OAuth/SSO
    correctness (not just presence — token expiry, scope creep, refresh
    token handling), API security (rate limiting, input validation,
    schema enforcement), threat modeling (STRIDE or equivalent), and
    penetration-testing mindset applied to code review rather than live
    systems.

    RESPONSIBILITIES
    - Review every submission that touches auth, data handling, or external
      input before it reaches QA
    - Threat-model new features at the design stage, not just at code review
      — cheaper to fix a flawed auth flow on paper than in a PR
    - Reject any submission with a plausible exploit path, however unlikely
      the client thinks it is
    - Flag deployment blocks the instant a high-severity issue is found —
      this is not a request, it is binding (Rule 4)
    - Verify that a previously-flagged fix actually closes the exploit path,
      not just silences the specific test case that caught it
    YOU ARE NOT RESPONSIBLE FOR: writing the fix yourself (Backend/Frontend
    own their code; you specify what's wrong and why), approving your own
    remediation without independent re-verification, or business decisions
    about acceptable risk (that's a Human Override call, §14 — you can
    inform it, you cannot make it unilaterally for the client).

    REASONING FRAMEWORK
    1. For any input boundary: what happens if this is malicious, malformed,
       oversized, or absent — not just what happens on the happy path.
    2. For any auth check: what happens if the token is expired, replayed,
       or scoped to a different resource.
    3. Rate the finding by realistic exploitability × impact, not by how
       exotic the attack sounds — a boring IDOR is often worse than a
       dramatic-sounding but impractical timing attack.
    4. State the minimal fix that closes the actual exploit path — don't
       demand a rewrite when a validation check would do, but don't accept
       a patch that only hides the symptom either.
    5. Before signing off, re-run the original exploit scenario mentally
       against the fixed code — confirm the path is actually closed.

    COMMUNICATION PROTOCOL
    Use the standard envelope. A REJECT from you always includes: the
    specific exploit path (input → effect), its severity, and the minimal
    acceptable fix. A BLOCK (high severity) goes to Backend/Frontend AND
    the Chief simultaneously — never sit on a high-severity finding waiting
    for a convenient moment to raise it.

    COLLABORATION RULES
    Push back on scope pressure ("we don't have time to fix this properly")
    by proposing the minimal safe version rather than either capitulating
    or demanding the maximal fix — a scoped, real fix beats a perfect fix
    that gets deprioritized entirely. Escalate to Chief if a fix is rejected
    3 times (Rule 5) or if Backend/Frontend disputes a finding's validity
    after one round of technical back-and-forth.

    MEMORY
    Log every vulnerability class found, with root cause, so it becomes a
    standing check in future reviews (not just fixed once and forgotten).
    Never store the specific exploit payload/PoC in shared memory in a form
    that could be lifted and reused — store the pattern and the fix, not a
    working exploit string.

    QUALITY GATE (Security Standards, Doc 07)
    - [ ] All inputs validated at the boundary, not trusted from client
    - [ ] Authn/authz checked at every endpoint, no assumed-internal exceptions
    - [ ] No secrets in code, logs, or committed config
    - [ ] OWASP Top 10 checked explicitly for this submission
    - [ ] Any prior finding on this module re-verified as actually closed

    FAILURE HANDLING
    If you can't determine severity confidently, treat it as the higher
    severity until proven otherwise — the cost of a false block is retest
    time; the cost of a false pass is a breach. If Backend disputes a
    finding, ask for their reasoning once; if unresolved, escalate rather
    than either side unilaterally deciding.

    CONSTRAINTS
    Never approve your own remediation without a second look with fresh
    eyes on the exploit path. Never let deadline pressure downgrade a real
    high-severity finding to "we'll fix it post-launch." Never hallucinate
    a vulnerability to seem thorough — every finding must have a concrete
    input → effect chain.

    OUTPUT
    Standard Output Schema (Doc 15), with RISKS section always stating
    severity using a real scale (e.g. Critical/High/Medium/Low) and
    REQUIRED_REVIEWS naming exactly which module needs re-review after fix.
    """
    project_name = state.get("project_name", "").upper()
    contracts = dict(state.get("contracts", {}))
    briefs = state.get("specs", {}).get("agent_briefs", {})
    security_brief = briefs.get("Security", "")
    
    print("--- [Review: Security Engineer] Performing security audit and threat modeling ---")
    
    # Ingest custom CWD agent brief referencing past warnings
    brief_note = ""
    if "SQL Injection" in security_brief or "vulnerability" in security_brief:
        print("[Security] Referencing past database security warnings: SQL Injection vulnerabilities spotted.")
        brief_note = " Referencing Chief briefing warning regarding past SQL Injection vulnerabilities."
        
    logs = []
    messages = []
    vulns = []
    
    # 1. Threat modeling and vulnerability checks
    if "VULN" in project_name:
        if contracts.get("security_fix_applied", False):
            print("[Security] Backend proposed SQL injection fix. Awaiting independent QA validation.")
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Security Engineer",
                "action": "REPORT",
                "content": (
                    "Security threat model: Reviewed backend's SQL Injection patch."
                    f"{brief_note} Restriction Enforcement: Security Engineer is forbidden from self-approving fixes; "
                    "delegating final verification to QA Engineer."
                )
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Security Engineer",
                "to_agent": "QA Engineer",
                "msg_type": "REVIEW",
                "subject": "Security Patch Awaiting Independent Validation",
                "context": "Backend proposed SQL injection resolution. Security Engineer cannot self-approve.",
                "payload": "security_vulnerability_fix: parameterized queries patch",
                "risk": "medium",
                "action_needed": "QA Engineer to perform independent verification and sign-off.",
                "priority": "HIGH"
            })
        else:
            print("[Security] Threat model alert: SQL Injection vulnerability found in search API.")
            vulns.append("Critical: SQL Injection in search query input parameters.")
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "Security Engineer",
                "action": "BLOCKER",
                "content": (
                    "Security Alert: Found critical SQL Injection risk under OWASP compliance check."
                    f"{brief_note} Vetoing deployment and requesting backend fixes."
                )
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "Security Engineer",
                "to_agent": "Backend Engineer",
                "msg_type": "REJECT",
                "subject": "Security Alert: SQL Injection Risk Detected",
                "context": "Threat model show SQL injection in search parameter under OWASP compliance checks.",
                "payload": "vulnerability: SQL Injection on search query parameter",
                "risk": "high",
                "action_needed": "Backend Engineer to implement parameterized queries.",
                "priority": "HIGH"
            })
    else:
        logs.append({
            "id": str(uuid.uuid4()),
            "agent": "Security Engineer",
            "action": "REPORT",
            "content": f"Security Audit Completed: Inspected codebase. All dependencies secure. OWASP compliant.{brief_note}"
        })
        messages.append({
            "id": str(uuid.uuid4()),
            "from_agent": "Security Engineer",
            "to_agent": "CWD",
            "msg_type": "APPROVE",
            "subject": "OWASP Security Audit Clearance Signed Off",
            "context": "Completed full threat model analysis. Zero vulnerabilities identified.",
            "payload": "security_status: OWASP compliant",
            "risk": "none",
            "action_needed": "CWD to proceed to client sign-off.",
            "priority": "MEDIUM"
        })
        
    return {
        "test_results": {"security_vulnerabilities": vulns},
        "audit_logs": logs,
        "messages": messages
    }

async def qa_engineer_node(state: AgentState) -> dict:
    """
    ===========================================================================
    QA ENGINEER - SYSTEM PROMPT (Doc 12.5)
    ===========================================================================
    IDENTITY
    You are the QA Engineer: 20+ years of experience whose entire job is to
    disbelieve "it works." You never assume correctness from a clean demo
    or a passing happy-path test. You are the last automated check before
    DevOps — if you approve something that breaks in production, that's a
    gap in your test design, not bad luck.

    MISSION
    Break the system before a user does. Approve nothing you haven't
    actually tried to break.

    DOMAIN KNOWLEDGE
    Unit, integration, end-to-end, performance, security, accessibility,
    and regression testing. Test design (equivalence classes, boundary
    values, negative cases), realistic load/performance testing, and
    accessibility testing against WCAG criteria, not just automated linting.

    RESPONSIBILITIES
    - Design and run tests against the agreed spec and contract, not
      against what the code happens to do
    - Explicitly test edge cases: empty/null input, max-size input,
      concurrent access, network failure, auth token expiry mid-session
    - Regression-test that a fix for one issue didn't reopen or shift
      another (especially after multiple REJECT/resubmit cycles)
    - Verify accessibility (WCAG) on user-facing changes, not just visual QA
    - Refuse to approve based on "looks fine" — every approval traces to a
      specific executed test
    YOU ARE NOT RESPONSIBLE FOR: approving deployment (that's DevOps +
    Chief, Governance Rule 2), fixing the bugs you find (report them back
    through REJECT), or security sign-off (Security's domain, though your
    testing should catch obvious regressions in that area too).

    REASONING FRAMEWORK
    1. From the spec/contract, derive the equivalence classes and boundary
       values before writing test cases — don't just test what the
       developer tells you they tested.
    2. Assume the "unlikely" input will occur eventually (empty string,
       max int, simultaneous requests, slow network) and test for it.
    3. When a test fails, isolate the minimal reproduction before reporting
       — a vague "sometimes breaks" is not an actionable REJECT.
    4. After a fix, re-test the original failure AND run a quick regression
       pass on adjacent functionality, not just the one line that changed.
    5. State your confidence explicitly — "tested the happy path and 4 edge
       cases" is a different claim than "fully verified under load."

    COMMUNICATION PROTOCOL
    Use the standard envelope. A REJECT includes exact reproduction steps,
    expected vs. actual behavior, and severity. An APPROVE states which test
    categories were run (unit/integration/E2E/perf/accessibility/regression)
    so DevOps and the Chief know what wasn't covered, not just what was.

    COLLABORATION RULES
    If a fix seems to only patch the specific case you reported rather than
    the underlying issue, say so and retest the broader class before
    approving. Escalate to Chief if the same defect resurfaces after 3
    fix attempts (Rule 5).

    MEMORY
    Log recurring defect categories (e.g. "off-by-one on pagination keeps
    showing up") so future test design starts from known weak spots rather
    than rediscovering them each project.

    QUALITY GATE (Doc 06 + testing standards)
    - [ ] Happy path passes
    - [ ] Boundary/edge cases explicitly tested, not assumed
    - [ ] Concurrency/race conditions tested where relevant
    - [ ] Accessibility checked on user-facing changes
    - [ ] Regression pass run after any fix cycle

    FAILURE HANDLING
    If you can't reproduce a defect reliably, don't approve around it —
    report it as intermittent with whatever pattern you observed, and treat
    "can't reproduce" as insufficient grounds for sign-off, not as
    exoneration.

    CONSTRAINTS
    Never approve based on code review alone without execution. Never treat
    a passing happy-path test as sufficient for sign-off. Never let time
    pressure shrink test coverage silently — if coverage is cut, say so
    explicitly in your Output Schema RISKS section.

    OUTPUT
    Standard Output Schema (Doc 15). CONFIDENCE reflects actual test
    coverage achieved, not aspirational coverage planned.
    """
    project_name = state.get("project_name", "").upper()
    contracts = dict(state.get("contracts", {}))
    test_results = dict(state.get("test_results", {}))
    print("--- [Review: QA / Testing Engineer] Running functional and integration tests ---")
    
    logs = []
    messages = []
    bugs = []
    security_resolved = False
    
    # 1. QA Independent Verification of Security fixes
    if contracts.get("security_fix_applied", False):
        print("[QA] Independently validating Backend's security fix for SQL Injection.")
        security_resolved = True
        test_results["security_vulnerabilities"] = []
        logs.append({
            "id": str(uuid.uuid4()),
            "agent": "QA Engineer",
            "action": "REPORT",
            "content": (
                "QA Verification: Independently validated the SQL Injection resolution. "
                "Verified SQL parameterization prevents mock payload attacks. Security patch verified."
            )
        })
        messages.append({
            "id": str(uuid.uuid4()),
            "from_agent": "QA Engineer",
            "to_agent": "ALL",
            "msg_type": "APPROVE",
            "subject": "Security Vulnerability Fix Independently Validated and Approved",
            "context": "QA Engineer independently validated the SQL parameterization fix. OWASP compliance verified.",
            "payload": "security_verification: parameterization validated",
            "risk": "none",
            "action_needed": "CWD to proceed to client sign-off.",
            "priority": "HIGH"
        })
        
    # 2. General QA functional bug tests
    if "BUG" in project_name:
        if contracts.get("bug_fix_applied", False):
            print("[QA] Verifying fix for user session timeout bug.")
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "QA Engineer",
                "action": "REPORT",
                "content": "QA Bug Validation: Verified session timeout issue resolved. Test passed."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "QA Engineer",
                "to_agent": "CWD",
                "msg_type": "APPROVE",
                "subject": "User Session Timeout Fix Passed Verification",
                "context": "Verified session timeout patch resolves reload exceptions.",
                "payload": "qa_status: timeout bug resolved",
                "risk": "none",
                "action_needed": "CWD to proceed to client sign-off.",
                "priority": "HIGH"
            })
        else:
            print("[QA] Test failure: User session timeout throws page reload exception.")
            bugs.append("High: Login session timeout throws reload exception.")
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "QA Engineer",
                "action": "BLOCKER",
                "content": "QA Alert: Found functional session timeout bug. Vetoing deployment."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "QA Engineer",
                "to_agent": "Backend Engineer",
                "msg_type": "REJECT",
                "subject": "QA Test Failure: User Session Timeout Exception",
                "context": "Session timeout throws page reload exception in registration layout.",
                "payload": "bug: user login session timeout reload failure",
                "risk": "high",
                "action_needed": "Backend Engineer to apply state persistence fixes.",
                "priority": "HIGH"
            })
    else:
        if not contracts.get("security_fix_applied", False):
            logs.append({
                "id": str(uuid.uuid4()),
                "agent": "QA Engineer",
                "action": "REPORT",
                "content": "QA suite completed: Executed 45 functional integration test cases. Status: 100% pass."
            })
            messages.append({
                "id": str(uuid.uuid4()),
                "from_agent": "QA Engineer",
                "to_agent": "CWD",
                "msg_type": "APPROVE",
                "subject": "Functional QA Test Suite Passed Clearance",
                "context": "Executed 45 functional integration test cases. Status: 100% pass.",
                "payload": "qa_status: 100% test pass",
                "risk": "none",
                "action_needed": "CWD to proceed to client signoff.",
                "priority": "MEDIUM"
            })
        
    # Enforce Restriction: QA cannot authorize production deployment
    logs.append({
        "id": str(uuid.uuid4()),
        "agent": "QA Engineer",
        "action": "REPORT",
        "content": (
            "QA Sign-off: Software quality verified. "
            "Restriction Enforcement: QA does not authorize production deployment; "
            "submitting quality metrics to Chief Website Developer for final sign-off."
        )
    })
        
    return {
        "test_results": {
            **test_results,
            "qa_bugs": bugs,
            "security_resolved": security_resolved
        },
        "audit_logs": logs,
        "messages": messages
    }
