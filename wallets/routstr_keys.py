#!/usr/bin/env python3
"""
RoutstrKeyManager handles storing API keys with encrypted GPG storage.
"""

import json
import os
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional

SECRETS_DIR = Path("secrets")
KEYS_FILE = SECRETS_DIR / "routstr-keys.json.gpg"


class RoutstrKeyManager:
    def __init__(self, gpg_passphrase: Optional[str] = None):
        self.passphrase = gpg_passphrase or os.getenv("CASHU_WALLET_PASSPHRASE")
        if not self.passphrase:
            raise ValueError("GPG passphrase required")
        self.keys = self._load_keys()

    def _load_keys(self) -> dict:
        if not KEYS_FILE.exists():
            return {"version": 1, "keys": {}}
        result = subprocess.run(
            [
                "gpg",
                "--decrypt",
                "--batch",
                "--yes",
                "--passphrase",
                self.passphrase,
                str(KEYS_FILE),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            return {"version": 1, "keys": {}}
        return json.loads(result.stdout)

    def _save_keys(self):
        SECRETS_DIR.mkdir(exist_ok=True)
        json_data = json.dumps(self.keys, indent=2)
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
            raise RuntimeError(f"Failed to save keys: {proc.stderr}")
        with open(KEYS_FILE, "w") as f:
            f.write(proc.stdout)

    def store_key(
        self,
        name: str,
        api_key: str,
        balance_msats: Optional[int] = None,
        wallet_name: Optional[str] = None,
    ):
        self.keys["keys"][name] = {
            "api_key": api_key,
            "balance_msats": balance_msats,
            "wallet_name": wallet_name,
            "created": datetime.now().isoformat(),
            "last_used": None,
            "status": "active",
        }
        self._save_keys()

    def get_key(self, name: str) -> str:
        if name not in self.keys.get("keys", {}):
            raise ValueError(f"Key {name} not found")
        self.keys["keys"][name]["last_used"] = datetime.now().isoformat()
        self._save_keys()
        return self.keys["keys"][name]["api_key"]

    def delete_key(self, name: str):
        if name in self.keys.get("keys", {}):
            del self.keys["keys"][name]
            self._save_keys()

    def list_keys(self):
        return self.keys.get("keys", {})
