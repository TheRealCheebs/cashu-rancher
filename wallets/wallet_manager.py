#!/usr/bin/env python3
"""
WalletManager handles Rancher/Cattle wallets, GPG encryption, and cocod integration.
"""

import json
import os
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional

SECRETS_DIR = Path("secrets")
WALLETS_FILE = SECRETS_DIR / "wallets.json.gpg"
DEFAULT_MINT = "https://mint.minibits.cash/Bitcoin"


class WalletManager:
    def __init__(self, gpg_passphrase: Optional[str] = None):
        self.passphrase = gpg_passphrase or os.getenv("CASHU_WALLET_PASSPHRASE")
        if not self.passphrase:
            raise ValueError("GPG passphrase required")
        self.wallets = self._load_wallets()

    def _load_wallets(self) -> dict:
        if not WALLETS_FILE.exists():
            return {"version": 1, "default_wallet": None, "wallets": {}}
        result = subprocess.run(
            [
                "gpg",
                "--decrypt",
                "--batch",
                "--yes",
                "--passphrase",
                self.passphrase,
                str(WALLETS_FILE),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"Failed to decrypt wallets: {result.stderr}")
        return json.loads(result.stdout)

    def _save_wallets(self):
        SECRETS_DIR.mkdir(exist_ok=True)
        json_data = json.dumps(self.wallets, indent=2)
        proc = subprocess.run(
            [
                "gpg",
                "--symmetric",
                "--armor",
                "--batch",
                "--yes",
                "--passphrase",
                self.passphrase,
            ],
            input=json_data,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Failed to encrypt wallets: {proc.stderr}")
        with open(WALLETS_FILE, "w") as f:
            f.write(proc.stdout)

    def create_wallet(
        self,
        name: str,
        parent: Optional[str] = None,
        fund: int = 0,
        mnemonic: Optional[str] = None,
    ):
        """Create a new wallet (Rancher or Cattle)."""
        if self.wallet_exists(name):
            raise ValueError(f"Wallet {name} already exists")

        if not self._cocod_installed():
            raise RuntimeError(
                "cocod is not installed. Install with `npm install -g cocod`"
            )

        # Initialize wallet
        temp_dir = "/tmp/cocod-init"
        os.system(f"rm -rf {temp_dir} ~/.config/cocod-temp")
        os.makedirs(temp_dir, exist_ok=True)
        env = os.environ.copy()
        env["HOME"] = temp_dir

        cmd = ["cocod", "init"]
        if mnemonic:
            cmd.append(mnemonic)

        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        if result.returncode != 0:
            raise RuntimeError(f"Failed to initialize wallet: {result.stderr}")

        # Extract mnemonic
        mnemonic_line = None
        for line in result.stdout.splitlines() + result.stderr.splitlines():
            if "Mnemonic:" in line:
                mnemonic_line = line.split("Mnemonic:")[1].strip()
                break
        mnemonic_line = mnemonic_line or mnemonic or "unknown"

        # Get mint from cocod config
        mint_url = DEFAULT_MINT
        config_path = os.path.join(temp_dir, ".cocod/config.json")
        if os.path.exists(config_path):
            with open(config_path) as f:
                config = json.load(f)
                mint_url = config.get("mintUrl", DEFAULT_MINT)

        # Store wallet
        self.wallets["wallets"][name] = {
            "mnemonic": mnemonic_line,
            "mintUrl": mint_url,
            "balance": fund,
            "created": datetime.now().isoformat(),
            "parent": parent,
            "type": "cattle" if parent else "rancher",
            "last_sync": None,
        }

        if not self.wallets.get("default_wallet"):
            self.wallets["default_wallet"] = name

        self._save_wallets()
        return self.wallets["wallets"][name]

    def wallet_exists(self, name: str) -> bool:
        return name in self.wallets.get("wallets", {})

    def list_wallets(self):
        return self.wallets.get("wallets", {})

    def get_wallet(self, name: str) -> dict:
        if not self.wallet_exists(name):
            raise ValueError(f"Wallet {name} not found")
        return self.wallets["wallets"][name]

    def set_default_wallet(self, name: str):
        if not self.wallet_exists(name):
            raise ValueError(f"Wallet {name} not found")
        self.wallets["default_wallet"] = name
        self._save_wallets()

    def sync_wallet(self, name: Optional[str] = None):
        """Sync wallet balance from cocod."""
        if name is None:
            name = self.wallets.get("default_wallet")
        wallet = self.get_wallet(name)
        mnemonic = wallet["mnemonic"]

        temp_dir = "/tmp/cocod-sync"
        os.system(f"rm -rf {temp_dir} ~/.config/cocod-sync")
        os.makedirs(temp_dir, exist_ok=True)
        env = os.environ.copy()
        env["HOME"] = temp_dir

        subprocess.run(["cocod", "init", mnemonic], capture_output=True, env=env)
        result = subprocess.run(
            ["cocod", "balance"], capture_output=True, text=True, env=env
        )

        # Parse balance
        try:
            balance_data = json.loads(result.stdout)
            total_msats = sum([v.get("sats", 0) * 1000 for v in balance_data.values()])
            wallet["balance"] = total_msats // 1000
            wallet["last_sync"] = datetime.now().isoformat()
            self._save_wallets()
        except Exception:
            pass

    @staticmethod
    def _cocod_installed() -> bool:
        return subprocess.run(["which", "cocod"], capture_output=True).returncode == 0
