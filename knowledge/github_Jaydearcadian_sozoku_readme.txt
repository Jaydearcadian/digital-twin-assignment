# Sozoku MVP

Sozoku is a Solana inheritance and wallet-succession MVP that uses Arcium for the parts that actually need confidential computation.

This repo is the current MVP codebase, not the aspirational end-state whitepaper.

## What the MVP does

- creates a vault PDA for an owner
- stores an encrypted successor commitment on-chain
- supports guardian-based and inactivity-based triggering
- queues inheritance computation through Arcium
- releases funds to the stored beneficiaries
- queues successor verification through Arcium
- allows ownership handoff after a successful succession callback

## What is real today

### Live contract state

- Program ID: `78en9Rv29k1bx2FtfymywD7qjvZT9STcRJr7Lauj2tDV`
- MXE lookup table: `2CYJ3cwZScvQM9FeQYCkqZA3f876BdyPfT4VeuMxqYkS`
- Circuit base URL: `https://pub-2a3d9f19927c460680a1039815980ddb.r2.dev`
- Active inheritance comp-def: `execute_inheritance_v2`
- Active inheritance comp-def account: `24Txs3LjyGXNLAgGEvtHM98NoJ5YzCKUw1rr2VchS6xu`
- Active succession comp-def: `verify_and_seal_succession_v6`
- Active succession comp-def account: `CzzKCxpzaKKo8cT66vexE3q9xKTsYRkgSN2uHpMbjbZp`

### Confidential pieces that are actually in the critical path

- `successor_encrypted` is stored on-chain as `Enc<Shared, [u128; 2]>`
- `shares_encrypted` is stored on-chain as `Enc<Mxe, [u16; 8]>`
- `balance_encrypted` is stored on-chain as `Enc<Mxe, u64>`
- `execute_inheritance_v2` now binds inheritance inputs to vault state instead of trusting caller-supplied ciphertext blobs
- `verify_and_seal_succession_v6` compares the committed encrypted successor against the claimant signer inside Arcium

## Current privacy boundary

What is genuinely private in the current MVP:
- committed successor identity at rest
- successor verification inside Arcium MPC
- sealed inheritance outputs before beneficiary-side decryption

What is not yet private in the current MVP:
- vault lamport balance on Solana
- claimant identity at claim time
- beneficiary shares in the execution path
- final payout amounts after release transfers

## Current known limits

This MVP is good enough for devnet demonstration and submission, but it is not production complete.

Important limitations:
- beneficiary shares are still stored plaintext for transfer math
- vault balance is still publicly visible as lamports on-chain
- current Arcium devnet behavior can leave succession computations queued without callback finalization
- the repo was cleaned for publishing, so local build artifacts and local keys are intentionally not included

Verified stuck succession queue examples on current Arcium devnet:
- `8QG9y3VuCPJpyygcbYi9LAk47nMDgEehfPx4eFmF7KLs`
- `CVUcTLYVQNKxX5N4FjsSAVw1q8mNeM3p7jp66gsQSnbt`

## Important fixes already in this MVP

- `release()` now validates payout accounts against stored beneficiaries before transferring funds
- inheritance queueing now derives encrypted inputs from vault state
- successor verification uses the correct shared-encryption model for the committed successor path

## Build

This repo was intentionally cleaned before publishing. You must regenerate local dependencies and build artifacts.

### Prerequisites

- Node `20.19.0`
- Rust / Cargo
- Solana CLI
- Anchor CLI `0.32.1`
- `arcup`
- `arcium`

### Install

```bash
npm install
```

### Build circuits and program

```bash
./scripts/with-toolchain.sh arcium build
./scripts/with-toolchain.sh anchor build
```

### Typecheck and tests

```bash
npm run typecheck
npm test
```

## Devnet environment

```bash
export ANCHOR_PROVIDER_URL=https://api.devnet.solana.com
export ANCHOR_WALLET=keys/devnet-id.json
export ARCIUM_RECOVERY_SET_SIZE=4
export ARCIUM_LUT_ADDRESS=2CYJ3cwZScvQM9FeQYCkqZA3f876BdyPfT4VeuMxqYkS
export SOZOKU_CIRCUIT_BASE_URL=https://pub-2a3d9f19927c460680a1039815980ddb.r2.dev
```

## Useful commands

Create a vault on devnet:

```bash
npm run create-vault:devnet -- \
  --successor <SUCCESSOR_PUBKEY> \
  --beneficiary <BENEFICIARY_1_PUBKEY:6000> \
  --beneficiary <BENEFICIARY_2_PUBKEY:4000>
```

Initialize comp defs:

```bash
npm run init-comp-defs
```

Run the scripted demo flow:

```bash
npm run demo:devnet
npm run demo:devnet -- --execute
```

Monitor a computation account on devnet:

```bash
npm run monitor:computation -- --computation <COMPUTATION_PUBKEY>
```

## Repo layout

```text
sozoku-mvp/
├── encrypted-ixs/          # Arcium confidential instructions
├── programs/sozoku/        # Anchor program
├── app/src/lib/            # TS client helpers and demo flow
├── scripts/                # devnet scripts and utilities
├── tests/                  # host-side and devnet tests
├── Anchor.toml
├── Arcium.toml
├── Cargo.toml
└── package.json
```

## Notes for a submission/demo

The honest MVP claim is:
- Sozoku already uses Arcium for private successor commitment and private successor verification
- inheritance queueing is live on devnet
- succession queueing is live on devnet
- full succession callback finalization currently depen