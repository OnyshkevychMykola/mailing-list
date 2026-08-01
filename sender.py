import argparse
import asyncio
import os
import sys

from dotenv import load_dotenv

from ai_rewriter import rewrite_message
from csv_loader import load_recipients
from logger import log_result, print_summary
from telegram_sender import TelegramSender

load_dotenv()


def parse_args():
    parser = argparse.ArgumentParser(description="Send personalized Telegram invitations.")
    parser.add_argument("--csv", required=True, help="Path to recipients CSV file.")
    parser.add_argument("--channel", default="telegram", choices=["telegram"], help="Channel to send through (default: telegram).")
    parser.add_argument("--message", default=None, help="Base invitation message text (overrides MESSAGE in .env).")
    parser.add_argument("--link", default=None, help="Link to include in the message (overrides LINK in .env).")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print rewritten messages without sending.",
    )
    return parser.parse_args()


def get_env(key: str) -> str:
    value = os.getenv(key)
    if not value:
        print(f"[ERROR] Missing environment variable: {key}")
        sys.exit(1)
    return value


async def run(args):
    message = args.message or get_env("MESSAGE")
    link = args.link or get_env("LINK")
    footer = os.getenv("FOOTER", "")

    recipients = load_recipients(args.csv)
    if not recipients:
        print("[ERROR] No valid recipients found in CSV.")
        sys.exit(1)

    print(f"Loaded {len(recipients)} recipient(s).")

    if args.dry_run:
        print("\n--- DRY RUN — messages will NOT be sent ---\n")
        for r in recipients:
            msg = rewrite_message(message, link, r.name, footer)
            print(f"To: {r.name} ({r.contact})")
            print(f"Message:\n{msg}\n{'-' * 40}")
        return

    api_id = int(get_env("TELEGRAM_API_ID"))
    api_hash = get_env("TELEGRAM_API_HASH")
    delay = float(os.getenv("SEND_DELAY_SECONDS", "5"))

    sent = 0
    failed = 0

    async with TelegramSender(api_id, api_hash, delay=delay) as tg:
        for i, r in enumerate(recipients, start=1):
            print(f"[{i}/{len(recipients)}] Preparing message for {r.name} ({r.contact})...")
            try:
                msg = rewrite_message(message, link, r.name, footer)
            except Exception as e:
                print(f"  [ERROR] AI rewrite failed: {e}")
                log_result(r.name, r.contact, success=False, error=f"AI rewrite error: {e}")
                failed += 1
                continue

            result = await tg.send(r.contact, msg)

            if result.success:
                print(f"  [OK] Sent.")
                sent += 1
            else:
                print(f"  [FAIL] {result.error}")
                failed += 1

            log_result(r.name, r.contact, result.success, result.error)

            if isinstance(result.error, str) and "PeerFloodError" in result.error:
                print("[ABORT] PeerFloodError detected — stopping to protect the account.")
                break

    print_summary(sent, failed)


def main():
    args = parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
