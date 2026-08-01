import asyncio
import os
from dataclasses import dataclass
from pathlib import Path

from telethon import TelegramClient
from telethon.errors import (
    FloodWaitError,
    PeerFloodError,
    UserPrivacyRestrictedError,
)


SESSIONS_DIR = Path(__file__).parent / "sessions"


@dataclass
class SendResult:
    success: bool
    error: str | None = None


class TelegramSender:
    def __init__(self, api_id: int, api_hash: str, delay: float = 5.0):
        self.delay = delay
        SESSIONS_DIR.mkdir(exist_ok=True)
        session_path = str(SESSIONS_DIR / "sender")
        self._client = TelegramClient(session_path, api_id, api_hash)

    async def __aenter__(self):
        await self._client.start()
        return self

    async def __aexit__(self, *args):
        await self._client.disconnect()

    async def send(self, contact: str, message: str) -> SendResult:
        try:
            await self._client.send_message(contact, message)
            await asyncio.sleep(self.delay)
            return SendResult(success=True)
        except FloodWaitError as e:
            wait = e.seconds
            print(f"[FLOOD] Telegram flood limit hit — waiting {wait}s...")
            await asyncio.sleep(wait + 5)
            # retry once after flood wait
            try:
                await self._client.send_message(contact, message)
                return SendResult(success=True)
            except Exception as retry_err:
                return SendResult(success=False, error=str(retry_err))
        except PeerFloodError:
            return SendResult(
                success=False,
                error="PeerFloodError: too many messages sent. Stop and wait before resuming.",
            )
        except UserPrivacyRestrictedError:
            return SendResult(
                success=False,
                error="User privacy settings prevent receiving messages.",
            )
        except Exception as e:
            return SendResult(success=False, error=str(e))
