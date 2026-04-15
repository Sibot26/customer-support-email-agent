"""Node: schedule follow-ups via APScheduler."""

import asyncio
import logging

from src.schemas.state import AgentState
from src.services.task_scheduler import schedule_followup_task

logger = logging.getLogger(__name__)


def schedule_followup(state: AgentState) -> AgentState:
    """Schedule a follow-up email task based on category."""
    email = state["email"]
    category = state.get("category")
    message_id = email.message_id or ""

    try:
        try:
            loop = asyncio.get_event_loop()
            task_id = loop.run_until_complete(
                schedule_followup_task(
                    email_sender=email.sender,
                    category=str(category),
                    message_id=message_id,
                )
            )
        except RuntimeError:
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, schedule_followup_task(
                    email_sender=email.sender,
                    category=str(category),
                    message_id=message_id,
                ))
                task_id = future.result()

        if task_id:
            state["followup_scheduled"] = True
            state["followup_task_id"] = task_id
        else:
            state["followup_scheduled"] = False

    except Exception as exc:
        logger.warning("Follow-up scheduling failed: %s", exc)
        state["followup_scheduled"] = False

    return state
