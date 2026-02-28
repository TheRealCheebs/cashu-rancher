#!/usr/bin/env python3
import argparse
from wallets.wallet_manager import WalletManager


def main():
    parser = argparse.ArgumentParser(description="Wallet CLI")
    subparsers = parser.add_subparsers(dest="command")

    # Create wallet
    create = subparsers.add_parser("create", help="Create wallet")
    create.add_argument("--name", required=True)
    create.add_argument("--parent", help="Parent wallet for cattle")
    create.add_argument("--fund", type=int, default=0)
    create.add_argument("--mnemonic", help="Optional mnemonic")

    # List wallets
    subparsers.add_parser("list", help="List wallets")

    # Show wallet
    show = subparsers.add_parser("show", help="Show wallet details")
    show.add_argument("--name", required=True)

    # Sync wallet
    sync = subparsers.add_parser("sync", help="Sync wallet balance")
    sync.add_argument("--name", help="Wallet name (default: active)")

    # Set default
    default = subparsers.add_parser("default", help="Set default wallet")
    default.add_argument("--name", required=True)

    args = parser.parse_args()
    manager = WalletManager()

    if args.command == "create":
        w = manager.create_wallet(args.name, args.parent, args.fund, args.mnemonic)
        print(f"✅ Created wallet: {args.name}")
    elif args.command == "list":
        wallets = manager.list_wallets()
        for n, w in wallets.items():
            print(f"{n}: {w['type']} balance={w['balance']} sats")
    elif args.command == "show":
        w = manager.get_wallet(args.name)
        print(w)
    elif args.command == "sync":
        manager.sync_wallet(args.name)
        print(f"✅ Synced wallet: {args.name or manager.wallets['default_wallet']}")
    elif args.command == "default":
        manager.set_default_wallet(args.name)
        print(f"✅ Default wallet set to {args.name}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
