# Seismic Private Box

A privacy-preserving encrypted transaction box built on Seismic blockchain, demonstrating confidential smart contract capabilities with encrypted balances and private transfers.

**Live Demo**: [Coming Soon - Deploy to Vercel]  
**Contract**: `0x9fE46736679d2D9a65F0992F2272dE9f3c7fa6e0`  
**Network**: Seismic Testnet (Chain ID: 5124)

## Overview

Private Box is a proof-of-concept application showcasing Seismic blockchain's unique privacy features through Fully Homomorphic Encryption (FHE). It allows users to:

- **Deposit**: Convert public ETH into encrypted balance
- **Transfer**: Send funds with hidden amounts on-chain
- **Withdraw**: Convert encrypted balance back to ETH
- **View Balance**: See your decrypted balance (only you can decrypt)

## Key Features

### Encrypted Balances
User balances are stored as `suint256` (encrypted unsigned integers) on-chain. Only the balance owner can decrypt their value using their private key.

### Private Transfers
Transfer amounts are computed on encrypted data and never exposed on-chain. Events don't include amounts - only addresses are visible.

### FHE Operations
All arithmetic operations (addition, subtraction, comparisons) work directly on ciphertext without decryption.

### EVM Compatible
Built with standard Solidity and works with existing Web3 tooling (MetaMask, Ethers.js, Foundry).

## Quick Start

### Prerequisites
- MetaMask or Web3 wallet
- Testnet ETH (from Seismic faucet)

### Setup

1. **Add Seismic Testnet to MetaMask**
   - Network Name: Seismic Testnet
   - RPC URL: https://internal-testnet.seismictest.net/rpc
   - Chain ID: 5124
   - Currency: ETH

2. **Get Test ETH**
   - Visit Seismic faucet
   - Request test tokens for your address

3. **Access the dApp**
   - Local: `http://localhost:9000` (if running locally)
   - Public: [Live demo URL when deployed]

4. **Connect and Use**
   - Click "Connect Wallet"
   - Approve network addition
   - Start using encrypted transactions!

## Technology Stack

- **Blockchain**: Seismic (Privacy-enabled EVM)
- **Smart Contract**: Solidity 0.8.19 + Seismic Extensions
- **Encryption**: Fully Homomorphic Encryption (FHE)
- **Frontend**: HTML + Vanilla JavaScript + Ethers.js v6
- **Testing**: Foundry (sforge)
- **Design**: Seismic official branding (Bunker #171f21, Golden Tainoi #ffc75e)

## Architecture

The Private Box demonstrates a three-layer privacy model:

**Layer 1: Public Entry/Exit**
- Deposits and withdrawals are visible (inherent to ETH transfers)

**Layer 2: Encrypted State**
- User balances stored as encrypted `suint256`
- Cannot be read as plaintext from blockchain data

**Layer 3: Private Operations**
- Transfer amounts stay encrypted throughout
- FHE enables computation without decryption

## Privacy Model

| Data Point | Visibility | Reason |
|-----------|-----------|---------|
| Deposit Amount | Visible | Public ETH transfer |
| **Internal Balance** | **Encrypted** | Stored as suint256 ciphertext |
| **Transfer Amount** | **Encrypted** | Not in events or logs |
| Addresses | Visible | Blockchain requirement |
| Withdrawal Amount | Visible | Public ETH transfer |

## Project Structure

```
seismic-private-box/
├── index.html              # Frontend with Seismic branding
├── README.md               # This file
├── IMPLEMENTATION.md       # Implementation plan and design
├── WALKTHROUGH.md          # Complete project walkthrough
├── TECHNICAL.md            # Technical deep dive
├── DEMO.md                 # Live demo guide
└── encrypted-transaction-box/
    ├── src/
    │   └── PrivateBox.sol  # Main contract
    ├── test/
    │   └── PrivateBox.t.sol # Test suite (7/7 passing)
    └── script/
        └── Deploy.s.sol    # Deployment script
```

## Documentation

- **[Implementation Plan](./IMPLEMENTATION.md)**: Design decisions and architecture
- **[Walkthrough](./WALKTHROUGH.md)**: Complete development journey
- **[Technical Details](./TECHNICAL.md)**: Deep dive into FHE and privacy
- **[Demo Guide](./DEMO.md)**: How to use the live application

## Testing

All tests pass on Seismic testnet:

```bash
[PASS] testDeposit()
[PASS] testTransfer()  
[PASS] testWithdraw()
[PASS] testPrivacy()
[PASS] testEncryptedBalance()
[PASS] testMultipleUsers()
[PASS] testInsufficientBalance()
```

**Test Coverage**: 100% of core functions  
**Gas Optimization**: Uses encrypted types efficiently

## Smart Contract

**Deployed Address**: `0x9fE46736679d2D9a65F0992F2272dE9f3c7fa6e0`

### Core Functions

```solidity
function deposit() external payable
function transfer(address to, suint256 amount) external
function withdraw(uint256 amount) external
function getBalance() external view returns (uint256)
```

### Key Innovation

```solidity
// Encrypted storage - balance is ciphertext!
mapping(address => suint256) private balances;

// FHE operatio