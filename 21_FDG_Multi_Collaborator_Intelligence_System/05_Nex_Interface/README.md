# 05_Nex_Interface

Working area for FMCIS integration with Nex and Baby Nex runtime architecture.

## Current architecture direction

- [[21_FDG_Multi_Collaborator_Intelligence_System/05_Nex_Interface/FMCIS-NEX-001 - Baby Nex Provider-Neutral Runtime Architecture|FMCIS-NEX-001 — Baby Nex Provider-Neutral Runtime Architecture]]

This interface preserves a critical boundary:

> **Claude may build Baby Nex; Baby Nex must never require Claude to survive.**

Baby Nex must use FDG-owned interfaces for knowledge, models, tools, memory, governance, and verification so Anthropic, OpenAI, local models, and future providers can remain replaceable collaborators.

Related architecture:

- [[03_Agentic Framework/00_AGENTIC_MODEL|Agentic Model]]
- [[03_Agentic Framework/AGENTIC_FRAMEWORK|Agentic Framework]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-000_Architecture_Foundation|FMCIS Architecture Foundation]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-003_Work_Package_Allocation|Work Package Allocation]]
- [[00_Nex/NEX-BOOTSTRAP|Nex Bootstrap]]

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[21_FDG_Multi_Collaborator_Intelligence_System/00_FMCIS_Home/FMCIS-0000 - FMCIS Master Index|FMCIS-0000 - FMCIS Master Index]] → this document

## Nex Adaptive Orchestration Capability — 2026-10-15

Nex orchestration across collaborators should consume:

- [[07_Nex_Core_Intelligence/NEX_CORE_ADAPTIVE_REASONING_AND_EXECUTION_CAPABILITY_STANDARD|Adaptive Reasoning & Execution Capability Standard]]
- [[07_Nex_Core_Intelligence/NEX_CORE_SIX_CAPABILITY_DEVELOPMENT_SCORECARD|Six-Capability Development Scorecard]]

FMCIS uses these capabilities to improve:
- problem framing before allocation;
- critical review of collaborator output;
- adaptation when a provider/tool is unavailable;
- work-package sizing and priority;
- governed decision routing;
- stakeholder/collaborator communication.

This does not make Nex a coordinator-only role. Nex remains the orchestrator that determines how specialist capabilities should be composed under governance.


## FDG CAD Specialist Agent and Local Bridge — 2026-12-19

- [[21_FDG_Multi_Collaborator_Intelligence_System/05_Nex_Interface/FMCIS-NEX-002 - FDG CAD Specialist Agent and Local Bridge Architecture|FMCIS-NEX-002 — FDG CAD Specialist Agent and Local Bridge Architecture]] — founder-directed architecture for a Nex CAD specialist sub-agent using an independent, reusable local CAD Bridge hosted by Baby Nex. AutoCAD is the first adapter. The bridge contract remains FDG-owned and provider/runtime-neutral. **Architecture direction recorded; implementation not started or verified.**

The CAD Agent is a delegated specialist role; the CAD Bridge is a reusable service; Baby Nex is a replaceable local runtime host. See FMCIS-NEX-002 for authority boundaries, security controls, phased work packages and MVP acceptance criteria.
