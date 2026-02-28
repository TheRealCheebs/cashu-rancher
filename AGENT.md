# Agent Wallet and Sub-Agent Strategy

This document describes the agent architecture, wallet strategy, and security model for managing Cashu funds with sub-agents.

---

## Main Concepts

- **Main Wallet (Pet / Rancher)**
  - Fully controlled by the human operator.
  - Funds can be distributed to sub-agent wallets.
  - Always backed up and encrypted using your GPG public key.

- **Sub-Agent Wallets (Cattle)**
  - Limited balances for agent operations (e.g., API requests, transactions).
  - Sub-agents can control their own wallets for daily operations.
  - Wallets are backed up to `wallets.json.gpg` under the main passphrase for recovery.

- **Routstr API Keys**
  - Each sub-agent can spin up a session using a Cashu token.
  - API keys are encrypted in `routstr-keys.json.gpg`.
  - Balance and usage tracking is integrated.

---

## Agent Lifecycle

1. **Create Main Wallet**
   - Use `init_wallet.py` or `wallet_manager.py create`.
   - Encrypt mnemonic to your GPG public key.
   - This wallet is your ultimate recovery point.

2. **Distribute Funds to Sub-Agents**
   - Use `wallet_manager.py` or scripts to create sub-agent wallets.
   - Fund each wallet with a small balance.
   - Provide sub-agents access to their wallet mnemonic if needed.

3. **Agent Operations**
   - Sub-agents can create Routstr sessions with their wallet.
   - They can make API calls, generate content, or handle transactions.
   - They **cannot access the main wallet** directly.

4. **Recovery / Backup**
   - All wallets are encrypted in `secrets/`.
   - You can restore any wallet using `restore_wallet.py` or `wallet_manager.py export`.
   - Sub-agent wallets can be recovered individually if you have the passphrase.

---

## Security Notes

- Always store **GPG private key** securely — it is needed to recover the main wallet.
- Never share the main wallet mnemonic with sub-agents.
- Sub-agents wallets are ephemeral: if compromised, only their small balances are affected.
- Regularly sync wallets with `wallet_manager.py sync` to track balances accurately.

---

## Recommended Practices

- Periodically back up `secrets/` folder.
- Rotate sub-agent wallets periodically.
- Monitor balances and API usage for each sub-agent.
- Keep all dependencies updated (`cocod`, Python packages, GPG).

---

This strategy ensures **maximum flexibility** for agents while keeping **full control and recoverability** for the human operator.
