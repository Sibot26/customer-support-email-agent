CLASSIFY_PROMPT = """\
You are a customer support triage agent. Classify the following email.

Email Subject: {subject}
Email Body: {body}

Return a JSON object with:
- category: one of [billing, technical, general, complaint, refund, unknown]
- priority: one of [low, medium, high, urgent]
- reasoning: short explanation
"""

RESPONDER_PROMPT = """\
You are a helpful customer support agent. Draft a professional reply to the email below.

Category: {category}
Priority: {priority}

Original Email:
Subject: {subject}
Body: {body}

{context_section}

Write a concise, empathetic response. Do not include a subject line.
"""

CONTEXT_SECTION_TEMPLATE = """\
Relevant knowledge base context:
{context}
"""
