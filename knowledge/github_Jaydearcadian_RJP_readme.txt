# Reasoned Judgment Protocol

Reasoned Judgment Protocol, or RJP, is a judgment layer for onchain behavior.

It exists to close the gap between raw onchain activity and actionable trust.
Wallets, agents, and contracts can all read transactions, approvals, balances,
and interaction history. That is not the same as knowing whether a counterparty
is safe, whether a permission target is risky, or whether a transaction should
go through.

RJP turns observed behavior into:

- reproducible evidence
- a domain-scoped case object
- a revisioned judgment on GenLayer
- compact mirrored consumption state on Base

The point is not to create another reputation score. The point is to create a
bounded, inspectable judgment that downstream systems can actually use.

## What RJP Does

The intended loop is:

1. observe wallet or contract behavior on Base
2. build reproducible evidence for one subject over one block window
3. evaluate that evidence into a bounded judgment on GenLayer
4. mirror the latest compact judgment back to Base
5. let agents, wallets, contracts, and humans consume that judgment cheaply
6. use the result to allow, deny, refresh, review, or coordinate

This means RJP is not just a data pipeline and not just an LLM wrapper. It is a
judgment system with explicit artifacts and explicit downstream behavior.

## What Exists Right Now

The current stack is real and working:

- an evidence builder that turns Base activity into reproducible case artifacts
- protocol objects for `DomainSpec`, `CaseObject`, `AssessmentArtifact`, and
  `JudgmentObject`
- a GenLayer intelligent contract that stores evidence and revisioned judgments
- a Base mirror contract for cheap read-side consumption
- Base consumer contracts that react to mirrored trust state
- benchmark harnesses for judgment-aware and non-judgment-aware agents
- a local API adapter for building evidence, building cases, and submitting live
  judgments
- a Next.js frontend under [`web/`](https://github.com/Jaydearcadian/RJP/tree/main/web)

## Current Domains

Two domains currently exist in the rebuilt protocol model:

- `counterparty_trust.base_trade_v1`
- `protocol_safety.base_erc20_permission_v1`

Current live benchmark domain:

- `counterparty_trust.base_trade_v1`

Current promoted second domain:

- `protocol_safety.base_erc20_permission_v1`
  - protocol-defined
  - locally tested
  - proven in isolated live flows
  - promoted on the main live contract and Base mirror for a dedicated subject

## Architecture

RJP is split into clear layers.

### 1. Evidence Layer

The evidence layer watches Base activity and produces normalized case artifacts.
It records:

- source network
- source chain id
- observation window
- derived features
- evidence manifest commitments
- Merkle root

Main files:

- [build_base_case.py](https://github.com/Jaydearcadian/RJP/blob/main/scripts/build_base_case.py)
- [verify_base_case.py](https://github.com/Jaydearcadian/RJP/blob/main/scripts/verify_base_case.py)
- [poll_base_subject.py](https://github.com/Jaydearcadian/RJP/blob/main/scripts/poll_base_subject.py)
- [poll_base_subjects.py](https://github.com/Jaydearcadian/RJP/blob/main/scripts/poll_base_subjects.py)
- [confirm_case_quorum.py](https://github.com/Jaydearcadian/RJP/blob/main/scripts/confirm_case_quorum.py)

### 2. Protocol Layer

The protocol layer defines the durable object model:

- `DomainSpec`
- `CaseObject`
- `AssessmentArtifact`
- `JudgmentObject`

Main files:

- [protocol/README.md](https://github.com/Jaydearcadian/RJP/blob/main/protocol/README.md)
- [protocol/DOMAIN_CONSUMPTION.md](https://github.com/Jaydearcadian/RJP/blob/main/protocol/DOMAIN_CONSUMPTION.md)
- [protocol/domains](https://github.com/Jaydearcadian/RJP/tree/main/protocol/domains)
- [protocol/schemas](https://github.com/Jaydearcadian/RJP/tree/main/protocol/schemas)

### 3. Judgment Layer

The judgment layer lives on GenLayer. It stores evidence, forms bounded
judgments, and keeps revision history.

Main files:

- [reasoned_judgment_pass.py](https://github.com/Jaydearcadian/RJP/blob/main/contracts/reasoned_judgment_pass.py)
- [LLM_EVALUATOR_DESIGN.md](https://github.com/Jaydearcadian/RJP/blob/main/LLM_EVALUATOR_DESIGN.md)

It supports:

- `deterministic` mode
- `llm` mode
- freshness windows
- revisioned judgment history
- protocol-style case, assessment, and judgment-object views

### 4. Base Consumption Layer

The Base side exists so consumers do not need to read GenLayer directly on the
hot path.

Main files:

- [BaseJudgmentMirror.sol](https://github.com/Jaydearcadian/RJP/blob/main/evm/BaseJudgmentMirror.sol)
- [BaseAgentActionDemo.sol](https://github.com/Jaydearcadian/RJP/blob/main/evm/BaseAgentActionDemo.sol)
- [BaseAgentDirectDemo.sol](https://github.com/Jaydearcadian/RJP/blob/main/evm/BaseAgentDirectDemo.sol)
- [publish_judgment_to_base.ts](https://github.com/Jaydearcadian/RJP/blob/main/scripts/publish_judgment_to_base.ts)
- [preview_base_handshake.ts](https://github.com/Jaydearcadian/RJP/blob/main/