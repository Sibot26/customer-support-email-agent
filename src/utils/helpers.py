"""General-purpose helpers."""

import uuid


def generate_message_id() -> str:
    return f"msg-{uuid.uuid4().hex[:12]}"
