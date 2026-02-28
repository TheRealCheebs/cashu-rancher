#!/usr/bin/env python3
"""
Initialize and encrypt a Cashu wallet for secure storage.

Usage:
    python init-wallet.py                    # Create new wallet
    python init-wallet.py --mnemonic "..."   # Import existing mnemonic
    python init-wallet.py --decrypt          # Decrypt and show wallet info
    python init-wallet.py --agent-access     # Decrypt for agent use (requires env var)
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Paths
IDENTITIES_DIR = Path("identities")
SECRETS_DIR = Path("secrets")
WALLET_FILE = SECRETS_DIR / "cashu-wallet.gpg"
PUBLIC_KEY = IDENTITIES_DIR / "public_key.asc"


def get_public_key():
    """Get the public key for encryption."""
    if not PUBLIC_KEY.exists():
        print(f"Error: Public key not found at {PUBLIC_KEY}")
        print("Please ensure your GPG public key is available.")
        sys.exit(1)
    return PUBLIC_KEY


def get_gpg_key_id():
    """Get the GPG key ID from the public key."""
    public_key = get_public_key()

    # Import the public key
    result = subprocess.run(
        ["gpg", "--import", str(public_key)], capture_output=True, text=True
    )

    # Get the key ID (fingerprint)
    key_result = subprocess.run(
        ["gpg", "--with-colons", "--list-keys"], capture_output=True, text=True
    )

    # Find the key ID
    key_id = None
    for line in key_result.stdout.split("\n"):
        if line.startswith("fpr"):
            key_id = line.split(":")[9]
            break

    if not key_id:
        print("Error: Could not find GPG key ID")
        sys.exit(1)

    return key_id


def encrypt_data(data: dict) -> bytes:
    """Encrypt data using GPG with the public key."""
    key_id = get_gpg_key_id()

    # Encrypt the data
    json_data = json.dumps(data, indent=2)
    encrypt_result = subprocess.run(
        [
            "gpg",
            "--encrypt",
            "--recipient",
            key_id,
            "--armor",
            "--trust-model",
            "always",
        ],
        input=json_data,
        capture_output=True,
        text=True,
    )

    if encrypt_result.returncode != 0:
        print(f"Error encrypting data: {encrypt_result.stderr}")
        sys.exit(1)

    return encrypt_result.stdout.encode()


def decrypt_wallet():
    """Decrypt and return wallet data."""
    if not WALLET_FILE.exists():
        return None

    # Try with environment variable first
    mnemonic_env = os.getenv("CASHU_WALLET_MNEMONIC")
    if mnemonic_env:
        # Return dummy wallet with mnemonic for agent use
        return {
            "name": "cashu-wallet",
            "created": "2026-02-12",
            "mnemonic": mnemonic_env,
            "mintUrl": "https://mint.minibits.cash/Bitcoin",
            "cashu": {"version": 1, "encrypted": False},
        }

    result = subprocess.run(
        ["gpg", "--decrypt", str(WALLET_FILE)], capture_output=True, text=True
    )

    if result.returncode != 0:
        print(f"Error decrypting wallet: {result.stderr}")
        print(
            "If you want the agent to access it, set CASHU_WALLET_MNEMONIC environment variable"
        )
        return None

    return json.loads(result.stdout)


def create_wallet(mnemonic: str = None):
    """Create a new Cashu wallet."""
    import subprocess

    # Check if cocod is installed
    result = subprocess.run(["which", "cocod"], capture_output=True)
    if result.returncode != 0:
        print("Error: cocod is not installed. Install with: npm install -g cocod")
        sys.exit(1)

    # Remove any existing wallet
    os.system("rm -rf ~/.cocod ~/.config/cocod")

    # Initialize wallet
    if mnemonic:
        result = subprocess.run(
            ["cocod", "init", mnemonic], capture_output=True, text=True
        )
    else:
        result = subprocess.run(["cocod", "init"], capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Error initializing wallet: {result.stderr}")
        sys.exit(1)

    # Extract mnemonic from output
    output = result.stdout + result.stderr
    mnemonic_line = None
    for line in output.split("\n"):
        if "Mnemonic:" in line:
            mnemonic_line = line.split("Mnemonic:")[1].strip()
            break

    if not mnemonic_line:
        # Try to read from config
        try:
            with open(os.path.expanduser("~/.cocod/config.json")) as f:
                config = json.load(f)
                mnemonic_line = config.get("mnemonic", mnemonic)
        except:
            mnemonic_line = mnemonic or "unknown"

    # Read config for additional details
    config_path = os.path.expanduser("~/.cocod/config.json")
    mint_url = "https://mint.minibits.cash/Bitcoin"  # default
    if os.path.exists(config_path):
        with open(config_path) as f:
            config = json.load(f)
            mint_url = config.get("mintUrl", mint_url)

    wallet_data = {
        "name": "cashu-wallet",
        "created": datetime.now().strftime("%Y-%m-%d"),
        "mnemonic": mnemonic_line,
        "mintUrl": mint_url,
        "cashu": {"version": 1, "encrypted": False},
    }

    return wallet_data


def main():
    parser = argparse.ArgumentParser(description="Cashu Wallet Manager")
    parser.add_argument("--mnemonic", help="Import existing mnemonic")
    parser.add_argument(
        "--decrypt", action="store_true", help="Decrypt and show wallet"
    )
    parser.add_argument(
        "--agent-access",
        action="store_true",
        help="Decrypt for agent use (requires CASHU_WALLET_MNEMONIC env var)",
    )
    args = parser.parse_args()

    # Ensure directories exist
    SECRETS_DIR.mkdir(exist_ok=True)

    if args.decrypt or args.agent_access:
        wallet = decrypt_wallet()
        if wallet:
            print(json.dumps(wallet, indent=2))
        else:
            print("No wallet found or could not decrypt")
        return

    # Check if wallet already exists
    if WALLET_FILE.exists():
        print(f"Wallet already exists at {WALLET_FILE}")
        print("Use --decrypt to view or delete the file to create a new one")
        sys.exit(1)

    print("Creating new Cashu wallet...")
    wallet_data = create_wallet(args.mnemonic)

    print(f"\nWallet created with mint: {wallet_data['mintUrl']}")
    print(f"\nIMPORTANT: Write down this mnemonic and keep it safe!")
    print(f"Mnemonic: {wallet_data['mnemonic']}")

    print("\nEncrypting wallet...")
    encrypted = encrypt_data(wallet_data)

    with open(WALLET_FILE, "wb") as f:
        f.write(encrypted)

    print(f"✅ Wallet encrypted and saved to {WALLET_FILE}")
    print(f"\nTo restore the wallet later, run:")
    print(f"  python skills/cashu-routstr/scripts/restore-wallet.py")
    print(f"\nFor agent access, set environment variable:")
    print(f'  export CASHU_WALLET_MNEMONIC="{wallet_data["mnemonic"]}"\n')


if __name__ == "__main__":
    main()
