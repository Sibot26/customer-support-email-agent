from src.schemas.email import EmailCategory, EmailPriority, IncomingEmail


def test_incoming_email_schema():
    email = IncomingEmail(
        sender="user@example.com",
        subject="Need help with my bill",
        body="Hi, I was charged twice this month.",
    )
    assert email.sender == "user@example.com"
    assert email.message_id is None


def test_email_category_values():
    assert EmailCategory.BILLING == "billing"
    assert EmailPriority.URGENT == "urgent"
