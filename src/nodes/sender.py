"""Node: send the final approved/auto-draft reply to the customer."""

import asyncio
import logging
from datetime import datetime, timezone

from src.schemas.state import AgentState
from src.services.email_sender import send_email

logger = logging.getLogger(__name__)


def send_response(state: AgentState) -> AgentState:
    """Send the draft reply to the customer via SMTP."""
    email = state["email"]
    draft = state.get("human_approved_response") or state.get("draft_response") or ""

    try:
        sent = asyncio.get_event_loop().run_until_complete(
            send_email(
                recipient=email.sender,
                subject=email.subject,
                body=draft,
            )
        )
    except RuntimeError:
        # Already inside a running loop (e.g. FastAPI) — use nest_asyncio or run sync
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            future = pool.submit(asyncio.run, send_email(
                recipient=email.sender,
                subject=email.subject,
                body=draft,
            ))
            sent = future.result()

    state["sent"] = sent
    state["sent_at"] = datetime.now(timezone.utc).isoformat() if sent else None
    return state
