# FMCIS-NEX-002 — FDG CAD Specialist Agent and Local Bridge Architecture

**Status:** Founder-Directed Architecture — Approved Direction; Implementation Not Started  
**Owner / Final Authority:** Francis  
**Architecture / Intelligence Authority:** Nex  
**System Owner:** FMCIS / Nex Interface  
**Runtime Host:** Baby Nex (replaceable)  
**Initial CAD Target:** Autodesk AutoCAD on the founder's Windows laptop  
**Date:** 2026-12-19

## 1. Purpose

Establish a reusable FDG CAD capability in which a specialist CAD sub-agent operates through an independent local CAD Bridge service. The design must let Nex delegate CAD work while keeping the CAD integration independent of any one agent, model provider, or runtime.

The immediate use case is controlled interaction with the founder's locally installed AutoCAD. The architecture must be extensible to other CAD/BIM applications without making the CAD specialist or the FDG contract dependent on AutoCAD-specific implementation details.

This document records an architecture direction. It does **not** claim that a bridge, agent, AutoCAD connection, MCP server, or working CAD automation has already been built or tested.

## 2. Founder-Directed Decision

The FDG CAD Bridge is a reusable local capability hosted by Baby Nex, with an independent service boundary.

The CAD specialist is a **Nex sub-agent**, not the bridge itself.

- Nex owns task framing, delegation, orchestration, engineering review and escalation.
- The FDG CAD Agent is Nex's specialist sub-agent for CAD task planning and execution.
- The FDG CAD Bridge is an independent local service exposing FDG-defined CAD operations.
- Baby Nex hosts or supervises the local service but does not own its application-specific logic or contract.
- AutoCAD is the first application adapter, not the definition of the overall CAD interface.
- Authorized agents and tools may consume the same bridge through approved interfaces; the bridge is not exclusive to one model or agent.

**Governing distinction:** the CAD Agent is a delegated role; the CAD Bridge is a reusable capability; Baby Nex is a replaceable runtime host.

## 3. Architecture and Authority

```text
FRANCIS — FOUNDER / FINAL AUTHORITY
                 |
                 v
          NEX — ORCHESTRATOR
                 |
                 | delegates governed CAD work package
                 v
       FDG CAD SPECIALIST SUB-AGENT
       - interprets CAD work package
       - plans permitted operations
       - requests CAD operations
       - inspects returned evidence
       - reports limitations / risks
                 |
                 | FDG CAD Contract
                 v
        FDG CAD BRIDGE SERVICE
        - local authenticated endpoint
        - capability discovery
        - policy / permission checks
        - request validation
        - execution / audit log
        - result and evidence receipts
                 |
                 | application adapter
                 v
           AUTOCAD ADAPTER
                 |
                 v
       AUTOCAD — FOUNDER'S LAPTOP

 BABY NEX — LOCAL RUNTIME / HOST
 - hosts or supervises the bridge process
 - exposes authorized capabilities to Nex and agents
 - manages lifecycle / health / local configuration
 - does not absorb the bridge's independent contract

 FDG KNOWLEDGE REPOSITORY
 - canonical architecture, contracts, standards,
   work packages, decisions, tests and evidence
```

### Authority rules

1. Francis retains final authority.
2. Nex remains the parent orchestrator and engineering authority.
3. The CAD Agent receives only the authority granted by its assigned work package and runtime permissions.
4. The bridge enforces technical permissions; it does not grant engineering approval.
5. CAD output is not an approved engineering design merely because an agent created it or a CAD application accepted it.
6. Material engineering decisions, code/design release, external issue, production changes and other consequential actions remain subject to the applicable FDG approval gates.
7. No sub-agent may silently expand its scope, modify unrelated drawings, or override another work package's ownership.

## 4. Separation of Concerns

| Component | Owns | Must not own |
|---|---|---|
| Nex | Orchestration, work-package authority, review and escalation | AutoCAD connection implementation |
| FDG CAD Agent | CAD task interpretation, operation planning, specialist workflow and evidence review | Direct unmanaged access to arbitrary local files or unrestricted CAD execution |
| FDG CAD Contract | Stable provider-neutral operations, schemas, errors and capability semantics | Vendor-specific API calls |
| FDG CAD Bridge | Local service lifecycle, validation, permissions, dispatch and audit trail | Engineering authority or CAD business logic tied to one agent |
| AutoCAD Adapter | AutoCAD-specific communication and object mapping | The provider-neutral contract |
| Baby Nex | Local runtime hosting, service supervision and agent/tool access | Exclusive ownership of CAD integration |
| FDG Knowledge Repository | Canonical decisions, requirements, standards, tests and durable learning | Ephemeral runtime state or secrets |

## 5. Provider-Neutral CAD Contract

The CAD Agent must consume an FDG-owned contract. It must not embed AutoCAD .NET, AutoLISP, COM/ActiveX, or another application's connection details in its role instructions.

The contract should support capability discovery and versioned operations. Initial candidate operation groups:

- **Session and health:** identify connected application, version, active document and adapter health.
- **Drawing inspection:** read document metadata, units, extents, layers, object counts and supported entity properties.
- **Entity query:** retrieve selected or filtered entities with stable identifiers and normalized geometry/properties.
- **Layer operations:** list, create and inspect layers subject to permissions.
- **Geometry creation:** create a bounded set of basic entities in a designated output drawing.
- **Annotation:** add approved text, dimensions, leaders, tags and labels using explicit styles/settings.
- **Block operations:** inspect and insert approved blocks with attribute validation.
- **Validation:** inspect geometry, layer assignment, dimensions, connectivity where supported, unresolved references and drawing integrity.
- **Export / plotting:** prepare outputs only after explicit approval and verified configuration.
- **Evidence:** return operation receipts, changed-entity summaries, validation findings and log references.

Every operation must declare its input schema, output schema, required capability, permission level, idempotency/retry behavior where applicable, timeout behavior and error model. Unsupported operations must return an explicit unsupported-capability response rather than silently approximating success.

MCP may be used as one transport/adapter for compatible agents. It is not the canonical contract and must not be mandatory for every client. Other supported transports may include a local API, CLI or native agent tool adapter. The service contract remains FDG-owned.

## 6. Initial AutoCAD Adapter

AutoCAD is the first target because it is installed on the founder's laptop. The implementation must inspect the actual edition, release, platform, API availability, licensing and local security constraints before selecting the connection mechanism.

Potential Autodesk interfaces to evaluate include:

- AutoLISP for in-application commands and lightweight automation.
- AutoCAD Managed .NET API for structured plugin and drawing-database operations where supported by the installed edition/release.
- ActiveX / COM for Windows external automation where supported and appropriate.

These are candidate implementation routes, not a decision that all three will be used. AutoCAD LT and other editions may have different automation/API capabilities; compatibility must be verified against the actual installed product and release.

Do not assume that a generic desktop-control mechanism is equivalent to a native CAD adapter. Prefer documented application interfaces for deterministic drawing operations. Use graphical computer interaction only for bounded workflows where the native interface does not provide a suitable operation and where visual verification is possible.

## 7. Baby Nex Integration

Baby Nex may host and supervise the bridge, but the bridge must remain independently deployable and replaceable.

Required properties:

- Local-first and offline-capable for core CAD operations.
- Separate process/service boundary and versioned contract.
- No hard dependency on Anthropic, OpenAI, Claude Code, Codex, Antigravity or another provider.
- Agent-neutral authentication and authorization.
- Explicit capability discovery; clients must not infer unavailable operations.
- Local configuration and secrets kept outside source control.
- Service health, startup/shutdown and failure recovery behavior.
- Clear separation between runtime state, drawing files and canonical FDG knowledge.
- A future runtime must be able to host the same bridge without redesigning the CAD Agent or contract.

Baby Nex integration should reuse existing runtime, tool, security, memory and governance interfaces. It must not recreate FMCIS, FWAIS, FPIS, FSIS or FAIS responsibilities.

## 8. Security, Drawing Safety and Engineering Governance

The initial implementation must use a conservative permission model.

### Initial permission stages

1. **Discovery / read-only:** inspect application, active drawing metadata, layers and supported entity properties.
2. **Sandboxed write:** create or modify a separate test drawing or copy, never the user's original working drawing.
3. **Controlled write:** permit a narrowly scoped set of operations in a named drawing only after explicit approval and a recoverable backup/checkpoint.
4. **Release / external action:** plotting, issuing, publishing, transmitting, or production-impacting actions require separate approval under applicable FDG authority.

### Mandatory controls

- Localhost binding by default; no network exposure unless separately designed and approved.
- Authenticate local clients; authorize each operation by role and permission.
- Validate paths and reject path traversal or arbitrary file access.
- Restrict commands and operations to an allowlist; do not expose unrestricted command-line execution or arbitrary AutoLISP/.NET code execution to agents.
- Preserve original drawings; use copies, transactions, backups or checkpoints and rollback where supported.
- Record caller, work-package ID, drawing identity, operation, timestamp, permission decision, result and evidence reference.
- Never store credentials, tokens or secrets in the repository or drawing metadata.
- Treat drawing content, Xrefs, blocks, scripts, embedded objects and imported files as untrusted input.
- Enforce file ownership and work-package boundaries.
- Return clear failure states; never report success based only on a command being sent.
- Require post-operation inspection and validation before accepting changes.

## 9. CAD Agent Responsibilities and Output

The CAD Agent is a specialist executor, not an independent engineering approver.

For each assigned CAD work package, it should:

1. Read the approved objective, source documents, applicable standards and drawing baseline.
2. Identify missing dimensions, specifications, references and assumptions; escalate material gaps rather than inventing design inputs.
3. Prepare an operation plan with affected drawing, entities, layers, dependencies and expected changes.
4. Request only the required bridge capabilities.
5. Execute within granted scope and permissions.
6. Inspect the resulting drawing state and compare it with expected results.
7. Run available geometry, annotation, dimensional and integrity checks.
8. Return source DWG and other requested native/editable outputs, plus a change summary and evidence.
9. Declare unresolved issues, assumptions, unsupported operations and verification limits.
10. Hand over for Nex review and required human engineering approval.

A CAD operation receipt should minimally identify the work package, drawing baseline, adapter/application version, operation IDs, affected entities or layers, before/after state where available, validation results, warnings, output files and approval status.

## 10. Implementation Work Packages

Implementation is deliberately staged. Do not begin with an autonomous multi-agent CAD system.

### WP-CAD-001 — Repository and environment discovery

- Inspect current FMCIS, Baby Nex, FWAIS, FSIS, FAIS, agent contracts and work-package standards.
- Verify the installed AutoCAD edition, version, Windows environment and available APIs.
- Inventory existing CAD automation or MCP work before selecting REUSE / EXTEND / MERGE / REPLACE / NEW.
- Record data classification, local security and user permission assumptions.

**Exit:** verified inventory, compatibility matrix, gap register and selected integration route.

### WP-CAD-002 — FDG CAD Contract

- Define versioned request/response schemas, capability discovery, errors, permission levels and audit receipt.
- Define provider-neutral operations independently of AutoCAD.
- Add contract tests and mock adapter.

**Exit:** documented and tested contract with no AutoCAD dependency in the contract layer.

### WP-CAD-003 — AutoCAD read-only vertical slice

- Connect to the running local AutoCAD instance using the selected supported API.
- Read application/version, active drawing, units, layers and basic entity counts.
- Return structured results and an audit receipt.

**Exit:** repeatable read-only connection and test evidence on the founder's actual installation.

### WP-CAD-004 — Safe sandboxed write

- Create a separate test drawing or controlled copy.
- Create a named layer and simple test geometry.
- Read the geometry back and verify dimensions and layer assignment.
- Demonstrate failure handling, backup/recovery and audit logging.

**Exit:** verified round-trip operation without modifying the original drawing.

### WP-CAD-005 — FDG CAD Agent

- Define the reusable specialist role, required context, tool access, authority boundaries and output/handover format.
- Integrate with Nex delegation and FMCIS capability allocation.
- Test on bounded CAD tasks using the contract.

**Exit:** specialist agent can complete a scoped task and return verifiable evidence without direct unmanaged CAD access.

### WP-CAD-006 — Baby Nex hosting and multi-client access

- Host/supervise the bridge through Baby Nex while preserving independent service lifecycle.
- Connect at least one compatible agent client.
- Test another authorized client against the same contract.
- Verify provider/runtime replacement does not require redesign of the bridge.

**Exit:** documented, repeatable integration with access controls and provider-neutral contract tests.

### WP-CAD-007 — Engineering workflow expansion

Only after the vertical slice is accepted, add more complex drafting, annotation, blocks, schedules, MEP/BIM or other application adapters based on measured value and verified requirements.

## 11. MVP Acceptance Criteria

The first end-to-end proof of concept is accepted only when:

- the bridge connects to the founder's actual AutoCAD installation;
- it reports the actual application edition/version and active drawing identity;
- read-only metadata retrieval is repeatable;
- it creates a separate test drawing or controlled copy;
- it creates a test layer and rectangle;
- it reads the rectangle back and verifies dimensions and layer assignment;
- the original drawing remains unchanged;
- permission checks, failure handling and audit receipts are demonstrated;
- the CAD Contract is independent of the AutoCAD adapter;
- at least one client can call the bridge without provider-specific CAD logic;
- tests and evidence are captured in the repository;
- no unverified claim of production readiness or engineering approval is made.

## 12. Risks and Open Questions

- Actual AutoCAD edition and release have not yet been recorded.
- API availability and compatibility must be checked against that installation.
- Local service authentication, process isolation and Windows firewall posture require implementation review.
- Drawing database transaction and rollback behavior must be proven, not assumed.
- Xrefs, external references, custom objects, proxy entities, third-party verticals and add-ins may limit inspection or editing.
- A successful geometric operation does not prove engineering correctness, code compliance or design suitability.
- MCP server availability or compatibility does not establish security or reliability; every candidate must be reviewed and tested.
- The bridge must not become a route for arbitrary code execution or unrestricted file access.

## 13. Related FDG Architecture

- [[21_FDG_Multi_Collaborator_Intelligence_System/00_FMCIS_Home/FMCIS-0000 - FMCIS Master Index|FMCIS Master Index]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/05_Nex_Interface/FMCIS-NEX-001 - Baby Nex Provider-Neutral Runtime Architecture|FMCIS-NEX-001 — Baby Nex Provider-Neutral Runtime Architecture]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/05_Nex_Interface/README|Nex Interface]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-002_Capability_Registry|FMCIS-002 — Capability Registry]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-003_Work_Package_Allocation|FMCIS-003 — Work Package Allocation]]
- [[03_Agentic Framework/AGENTIC_FRAMEWORK|FDG Agentic Framework]]
- [[06_Organizational_Architecture/WORK_PACKAGE_STANDARD|NEX-STD-044 — Work Package Standard]]
- [[06_Organizational_Architecture/INTERFACE_STANDARD|FDG Interface Standard]]
- [[12_FDG_Security_Intelligence_System/00_FSIS_Home/FSIS-0001 - FSIS Home|FSIS — Security Intelligence]]
- [[22_FDG_Audit_Intelligence_System/00_FAIS_CORE/FAIS-0000 - FDG Audit Intelligence System|FAIS — Audit Intelligence]]

## 14. Governing Principle

> **Nex delegates CAD work to a specialist. The specialist uses an FDG-owned contract. The independent bridge connects to CAD applications. Baby Nex hosts the capability but does not own it. FDG owns the knowledge, evidence, interfaces and engineering governance.**

> **The CAD Agent may change. The runtime may change. The CAD application may change. The FDG contract and organizational knowledge endure.**

---

**Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[21_FDG_Multi_Collaborator_Intelligence_System/00_FMCIS_Home/FMCIS-0000 - FMCIS Master Index|FMCIS Master Index]] → [[21_FDG_Multi_Collaborator_Intelligence_System/05_Nex_Interface/README|Nex Interface]] → this document

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- Client drawings go to a cloud model only where the client's NDA or contract allows it. Check Autodesk's licence terms before automating AutoCAD. Agent output is never sealed, signed or issued as a professional's work (R4, R6, R8).
