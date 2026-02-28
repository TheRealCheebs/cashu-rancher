import json
import os
import pytest
from unittest.mock import patch, MagicMock
from wallets.wallet_manager import WalletManager


@pytest.fixture
def manager(tmp_path):
    os.environ["CASHU_WALLET_PASSPHRASE"] = "testpass"
    # Redirect secrets file to temp directory
    from wallets import wallet_manager

    wallet_manager.SECRETS_DIR = tmp_path
    wallet_manager.WALLETS_FILE = tmp_path / "wallets.json.gpg"
    return WalletManager(gpg_passphrase="testpass")


def mock_subprocess_success(stdout="", stderr="", returncode=0):
    mock = MagicMock()
    mock.stdout = stdout
    mock.stderr = stderr
    mock.returncode = returncode
    return mock


@patch("wallets.wallet_manager.subprocess.run")
def test_create_wallet(mock_run, manager):
    def fake_run(cmd, *args, **kwargs):
        if cmd[0] == "which":
            return mock_subprocess_success(stdout="/usr/bin/cocod")
        elif cmd[0] == "cocod":
            return mock_subprocess_success(stdout="Mnemonic: test mnemonic")
        elif cmd[0] == "gpg":
            return mock_subprocess_success(stdout="encrypted-data")
        return mock_subprocess_success()

    mock_run.side_effect = fake_run

    wallet = manager.create_wallet("testwallet")

    assert wallet["mnemonic"] == "test mnemonic"
    assert wallet["type"] == "rancher"
    assert "testwallet" in manager.list_wallets()


@patch("wallets.wallet_manager.subprocess.run")
def test_wallet_exists(mock_run, manager):
    mock_run.return_value = mock_subprocess_success(stdout="Mnemonic: abc")
    manager.create_wallet("wallet1")
    assert manager.wallet_exists("wallet1")


@patch("wallets.wallet_manager.subprocess.run")
def test_set_default_wallet(mock_run, manager):
    mock_run.return_value = mock_subprocess_success(stdout="Mnemonic: abc")
    manager.create_wallet("wallet1")
    manager.set_default_wallet("wallet1")
    assert manager.wallets["default_wallet"] == "wallet1"


@patch("wallets.wallet_manager.subprocess.run")
def test_sync_wallet(mock_run, manager):
    def fake_run(cmd, *args, **kwargs):
        if cmd[0] == "cocod" and cmd[1] == "init":
            return mock_subprocess_success()
        elif cmd[0] == "cocod" and cmd[1] == "balance":
            return mock_subprocess_success(stdout=json.dumps({"mint": {"sats": 100}}))
        elif cmd[0] == "gpg":
            return mock_subprocess_success(stdout="encrypted")
        return mock_subprocess_success()

    mock_run.side_effect = fake_run

    manager.wallets["wallets"]["test"] = {
        "mnemonic": "abc",
        "mintUrl": "url",
        "balance": 0,
        "type": "rancher",
        "parent": None,
        "last_sync": None,
    }
    manager.wallets["default_wallet"] = "test"

    manager.sync_wallet("test")

    assert manager.wallets["wallets"]["test"]["balance"] == 100
    assert manager.wallets["wallets"]["test"]["last_sync"] is not None
