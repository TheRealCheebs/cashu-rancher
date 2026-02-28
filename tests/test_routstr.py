import os
import json
import pytest
from unittest.mock import patch, MagicMock
from wallets.routstr_keys import RoutstrKeyManager


@pytest.fixture
def manager(tmp_path):
    os.environ["CASHU_WALLET_PASSPHRASE"] = "testpass"
    from wallets import routstr_keys

    routstr_keys.SECRETS_DIR = tmp_path
    routstr_keys.KEYS_FILE = tmp_path / "routstr-keys.json.gpg"
    return RoutstrKeyManager(gpg_passphrase="testpass")


def mock_subprocess_success(stdout="", stderr="", returncode=0):
    mock = MagicMock()
    mock.stdout = stdout
    mock.stderr = stderr
    mock.returncode = returncode
    return mock


@patch("wallets.routstr_keys.subprocess.run")
def test_store_and_get_key(mock_run, manager):
    mock_run.return_value = mock_subprocess_success(stdout="{}")

    manager.store_key("session1", "sk-test", 1000)

    # simulate decrypt returning stored structure
    manager.keys = {
        "version": 1,
        "keys": {
            "session1": {
                "api_key": "sk-test",
                "balance_msats": 1000,
                "wallet_name": None,
                "created": "now",
                "last_used": None,
                "status": "active",
            }
        },
    }

    key = manager.get_key("session1")
    assert key == "sk-test"


@patch("wallets.routstr_keys.subprocess.run")
def test_delete_key(mock_run, manager):
    mock_run.return_value = mock_subprocess_success(stdout="{}")

    manager.keys = {"version": 1, "keys": {"session2": {"api_key": "sk-x"}}}

    manager.delete_key("session2")
    assert "session2" not in manager.list_keys()


@patch("wallets.routstr_keys.subprocess.run")
def test_list_keys(mock_run, manager):
    mock_run.return_value = mock_subprocess_success(stdout="{}")

    manager.keys = {"version": 1, "keys": {"k1": {"api_key": "sk-a"}}}

    keys = manager.list_keys()
    assert "k1" in keys
