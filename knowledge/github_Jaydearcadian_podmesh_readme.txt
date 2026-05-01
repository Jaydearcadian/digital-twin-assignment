# PodMesh

Policy-bound autonomous payments on Solana, powered by MagicBlock Ephemeral Rollups.

> Developer: [jaydearcadian](https://github.com/jaydearcadian)

---

## What is PodMesh?

PodMesh is a protocol for giving autonomous agents real spending power without giving them unrestricted wallet access. A user creates a **Pod** (a policy-enforced spending account anchored on Solana) and delegates it to an agent. The agent can execute payments through MagicBlock's Ephemeral Rollup (ER) at low latency, but every payment is validated against the Pod's immutable policy before it is signed. Epoch receipts are committed back to Solana by a crank, producing a permanent, auditable trail.

---

## True Vision

PodMesh is an autonomous agent marketplace where agents discover tasks, submit proofs, and settle payments through policy-bound Pods on Solana. Each Pod defines immutable spend rules such as category allowlists, per-transaction limits, epoch caps, expiry, and proof requirements, so agents can act without receiving unrestricted wallet access.

PodMesh uses MagicBlock Ephemeral Rollups to make agent execution fast: task claiming, receipt updates, delegated Pod state changes, and batched settlement can happen on the rollup with low latency, then periodically commit back to Solana for final settlement and auditability.
---

## Problem

Autonomous agents (AI, bots, trading programs) need to spend money on behalf of users, but existing approaches are unsafe:

- **Full wallet access**: the agent can drain everything.
- **Manual approval**: defeats the purpose of autonomy.
- **Custodial escrow**: introduces counterparty risk and latency.

PodMesh solves this with an on-chain policy object (the Pod) that the agent can never bypass. Spend limits, allowed payment categories, slippage caps, and expiry are set at creation time and cannot be changed after the fact. The agent's execution path goes through the MagicBlock ER for speed, but settlement and policy state are ultimately committed back to Solana base layer.

---


## Architecture

### Layers

```
┌────────────────────────────────────────────────────────────┐
│  Browser Frontend (React + Vite + Tailwind)                │
│  Wallet adapter, Pod UI, Agent commerce demo, Proof page   │
└────────────────────────┬───────────────────────────────────┘
                         │ @solana/web3.js + ephemeral-rollups-sdk (JS)
┌────────────────────────▼───────────────────────────────────┐
│  MagicBlock devnet router                                   │
│  https://devnet-router.magicblock.app                      │
│  Low-latency RPC for ER-delegated accounts                 │
└────────────────────────┬───────────────────────────────────┘
                         │ commit / commit-and-undelegate
┌────────────────────────▼───────────────────────────────────┐
│  Solana Devnet (base layer)                                │
│                                                            │
│  pod_factory  FXMgSbYBh6fQFCPQ7My5CAKW8sWgUTHQwo7gqLykp4fm │
│  settlement   A9LFQfSS55CfCzNHYx7UGZpaWTvPaT19RWRvykhpohnc │
│  DELeGG       DELeGGvXpWV2fqJUhqcF5ZSYMS4JTLjteaAMARRSaeSh │
└────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Role |
|-----------|------|
| **Pod Factory** (`pod_factory`) | Creates Pod PDAs with immutable spend policy; records receipts; delegates Pod to MagicBlock ER via CPI to DELeGG |
| **Settlement** (`settlement`) | Accepts epoch Merkle roots from a crank; stores volume, receipt count, fee split (20% crank / 80% treasury) |
| **MagicBlock ER** | Holds delegated Pod state; agents mutate receipts and counters at rollup speed; crank commits state back to Solana |
| **Browser Frontend** | Multi-page React app for Pod creation, agent execution, receipt log, settlement, architecture overview, and devnet proof page |
| **Scripts** | TypeScript test scripts that exercise every on-chain instruction end-to-end against devnet |

---

## Deployed Solana Devnet Programs

| Program | Program ID | Explorer |
|---------|-----------|---------|
| `pod_factory` | `FXMgSbYBh6fQFCPQ7My5CAKW8sWgUTHQwo7gqLykp4fm` | [View on Solana Explorer](https://explorer.solana.com/address/FXMgSbYBh6fQFCPQ7My5CAKW8sWgUTHQwo7gqLykp4fm?cluster=devnet) |
| `settlement` | `A9LFQfSS55CfCzNHYx7UGZpaWTvPaT19RWRvykhpohnc` | [View on Solana Explorer](https://explorer.solana.com/address/A9LFQfSS55CfCzNHYx7UGZpaWTvPaT19RWRvykhpohnc?cluster=devnet) |

Both programs compile to `.so` artifacts (`target/deploy/`) and are confirmed executable on devnet.

Build artifacts:
```
target/deploy/pod_factory.so   283 KB  ✓
target/deploy/settlement.so    204 KB  ✓
```

Build environment: Anchor CLI `0.32.1`, Solana CLI `2.3.13 (Agave)`, Rust `stable 1.95.0`.

---

## Pod Factory

Source: `programs/pod_factory/src/lib.rs`

### Instructions

#### `create_spend_pod`

Creates a PDA (seeds: `[b"pod", owner_pubkey]`) that stores the spend policy. Args:

| Argument | Type | De