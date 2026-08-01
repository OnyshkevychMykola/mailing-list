# Mailing List Sender

Send personalized Telegram invitations to a list of recipients. Each message is slightly rewritten by AI (GPT-4o-mini) so they don't look identical.

## Requirements

- Python 3.11+
- A Telegram account with API credentials from [my.telegram.org](https://my.telegram.org)
- An OpenAI API key

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy and fill in environment variables
copy .env.example .env
```

Edit `.env`:
```
TELEGRAM_API_ID=<your api_id from my.telegram.org>
TELEGRAM_API_HASH=<your api_hash from my.telegram.org>
OPENAI_API_KEY=<your OpenAI key>
SEND_DELAY_SECONDS=5
```

## Prepare your recipients CSV

Create a CSV file (e.g. `data/recipients.csv`):

```csv
name,channel,contact
John Doe,telegram,@johndoe
Jane Smith,telegram,+380501234567
Alice Johnson,telegram,@alice_tg
```

- `name` — recipient's name (used for message personalization)
- `channel` — `telegram` (only supported value currently)
- `contact` — Telegram `@username` or phone number in international format (`+380...`)

## Usage

### Dry run (preview messages without sending)

```bash
python sender.py \
  --csv data/recipients.csv \
  --message "Hi! We'd like to invite you to our event." \
  --link "https://example.com/event" \
  --dry-run
```

### Send for real

```bash
python sender.py \
  --csv data/recipients.csv \
  --message "Hi! We'd like to invite you to our event." \
  --link "https://example.com/event"
```

On the **first run**, Telethon will prompt you for your phone number and a verification code sent by Telegram. After that, a session file is saved to `sessions/` so you won't be asked again.

## Results

After sending, results are appended to `results.csv` (gitignored):

```
timestamp,name,contact,status,error
2026-08-01T11:00:00,John Doe,@johndoe,success,
2026-08-01T11:00:05,Jane Smith,+380501234567,failed,User privacy settings prevent receiving messages.
```

## Rate limiting

`SEND_DELAY_SECONDS` (default: 5) controls the pause between sends. Do not set it below 3 — Telegram may temporarily ban your account for flood abuse.

If a `PeerFloodError` is received, the script stops automatically to protect your account.

## Project structure

```
mailing-list/
├── sender.py              # CLI entry point
├── csv_loader.py          # CSV parsing and validation
├── ai_rewriter.py         # OpenAI message rewriting
├── telegram_sender.py     # Telethon client with rate limiting
├── logger.py              # results.csv logging
├── data/
│   └── recipients_example.csv
└── sessions/              # Telethon session files (gitignored)
```
