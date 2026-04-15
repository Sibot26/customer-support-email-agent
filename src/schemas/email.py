from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class EmailCategory(str, Enum):
    BILLING = "billing"
    TECHNICAL = "technical"
    GENERAL = "general"
    COMPLAINT = "complaint"
    REFUND = "refund"
    UNKNOWN = "unknown"


class EmailPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class IncomingEmail(BaseModel):
    sender: str = Field(..., description="Sender email address")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Email body content")
    message_id: Optional[str] = Field(default=None, description="Unique message ID")


class EmailResponse(BaseModel):
    message_id: Optional[str] = None
    category: EmailCategory = EmailCategory.UNKNOWN
    priority: EmailPriority = EmailPriority.MEDIUM
    draft_response: str = ""
    requires_human_review: bool = False
    reasoning: str = ""
