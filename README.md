# Cashu / Routstr Agent Project

This project provides a secure, multi-wallet agent framework using **Cashu** and **Routstr**, with GPG-encrypted storage for wallets and API keys. It supports:

- A **main wallet** you control (the "pet/rancher").
- Multiple **sub-agent wallets** (the "cattle") with limited funds.
- Full backup and recovery via **GPG encryption**.
- Integrated **Routstr session creation** for API requests using wallet funds.
- A **UV-compatible project structure** with tests.

---

## Project Structure

```

uv_project/
├─ wallets/
│  ├─ wallet_manager.py
│  ├─ init_wallet.py
│  ├─ restore_wallet.py
├─ routstr/
│  ├─ routstr_keys.py
│  └─ routstr_session.py
├─ identities/
│  └─ public_key.asc
├─ secrets/
│  ├─ wallets.json.gpg
│  └─ routstr-keys.json.gpg
├─ tests/
│  └─ test_wallet_manager.py
├─ pyproject.toml
├─ README.md
├─ AGENT.md
└─ .gitignore

````

---

## Setup

1. **Install dependencies:**

```bash
# Install Python packages
pip install -r requirements.txt

# Install cocod for Cashu wallets
npm install -g cocod
````

1. **GPG Key**
   Ensure your public key is in `identities/public_key.asc`. This key will be used to encrypt the main wallet.

2. **Environment Variables**

```bash
export CASHU_WALLET_PASSPHRASE="your-passphrase"
# Optional: for agent access to main wallet
export CASHU_WALLET_MNEMONIC="..."
```

---

## Usage

### Wallet Management

```bash
# Create a new wallet
python wallets/wallet_manager.py create --name main

# List wallets
python wallets/wallet_manager.py list

# Show wallet details
python wallets/wallet_manager.py show --name main

# Export mnemonic
python wallets/wallet_manager.py export --name main

# Sync wallet balance
python wallets/wallet_manager.py sync --name main
```

### Routstr Sessions

```bash
# Create a Routstr session using a wallet
python routstr/routstr_session.py --wallet main --amount 1000

# Store API key securely
python routstr/routstr_keys.py store --name gpt-session-1 --key "sk-..." --balance 100000
```

### Single Wallet Init / Restore

```bash
# Initialize a main wallet (with encryption)
python wallets/init_wallet.py

# Restore a wallet from encrypted backup
python wallets/restore_wallet.py
```

---

## Security

- All wallets and keys are stored **encrypted with GPG or passphrase**.
- Sub-agent wallets can only use their funds; you retain **full control of the master wallet**.
- Regularly back up `secrets/` and your GPG key.

---

## Testing

```bash
pytest tests/
```

---

## Notes

- Wallets follow the **pets vs cattle** model:

  - Main wallet = pet/rancher, fully recoverable.
  - Sub-agent wallets = cattle, ephemeral, funded with small balances.
- Designed for **agent-based automation**, but you can manually access any wallet or session at any time.
