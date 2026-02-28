#!/usr/bin/env python3
import argparse
from wallets.routstr_keys import RoutstrKeyManager


def main():
    parser = argparse.ArgumentParser(description="Routstr Key CLI")
    subparsers = parser.add_subparsers(dest="command")

    # Store key
    store = subparsers.add_parser("store")
    store.add_argument("--name", required=True)
    store.add_argument("--key", required=True)
    store.add_argument("--balance", type=int)
    store.add_argument("--wallet")

    # Get key
    get = subparsers.add_parser("get")
    get.add_argument("--name", required=True)

    # Delete key
    delete = subparsers.add_parser("delete")
    delete.add_argument("--name", required=True)

    # List keys
    subparsers.add_parser("list")

    args = parser.parse_args()
    manager = RoutstrKeyManager()

    if args.command == "store":
        manager.store_key(args.name, args.key, args.balance, args.wallet)
        print(f"✅ Stored key: {args.name}")
    elif args.command == "get":
        key = manager.get_key(args.name)
        print(key)
    elif args.command == "delete":
        manager.delete_key(args.name)
        print(f"✅ Deleted key: {args.name}")
    elif args.command == "list":
        keys = manager.list_keys()
        for n, k in keys.items():
            print(
                f"{n}: balance={k.get('balance_msats')} msats wallet={k.get('wallet_name')}"
            )
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
