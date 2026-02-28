#!/usr/bin/env python3
"""
Restore Cashu wallet from encrypted backup.

Usage:
    python restore-wallet.py              # Restore to cocod
    python restore-wallet.py --show       # Just show mnemonic without restoring
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

WALLET_FILE = Path("secrets/cashu-wallet.gpg")


def decrypt_wallet():
    """Decrypt and return wallet data."""
    if not WALLET_FILE.exists():
        print(f"Error: Wallet file not found at {WALLET_FILE}")
        print("Run init-wallet.py first to create a wallet")
        sys.exit(1)

    result = subprocess.run(
        ["gpg", "--decrypt", str(WALLET_FILE)], capture_output=True, text=True
    )

    if result.returncode != 0:
        print(f"Error decrypting wallet: {result.stderr}")
        sys.exit(1)

    return json.loads(result.stdout)


def restore_wallet(wallet_data):
    """Restore wallet to cocod."""
    # Remove any existing wallet
    os.system("rm -rf ~/.cocod ~/.config/cocod")

    # Initialize with mnemonic
    mnemonic = wallet_data["mnemonic"]
    result = subprocess.run(["cocod", "init", mnemonic], capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Error restoring wallet: {result.stderr}")
        sys.exit(1)

    print("✅ Wallet restored successfully!")

    # Check balance
    result = subprocess.run(["cocod", "balance"], capture_output=True, text=True)
    print(f"\nWallet balance:")
    print(result.stdout or result.stderr)


def main():
    parser = argparse.ArgumentParser(description="Restore Cashu Wallet")
    parser.add_argument(
        "--show", action="store_true", help="Just show mnemonic without restoring"
    )
    args = parser.parse_args()

    wallet_data = decrypt_wallet()

    if args.show:
        print("Wallet Information:")
        print(json.dumps(wallet_data, indent=2))
        return

    print("Restoring Cashu wallet...")
    print(f"Mint: {wallet_data['mintUrl']}")
    restore_wallet(wallet_data)


if __name__ == "__main__":
    main()
