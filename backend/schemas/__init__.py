from .customer import CustomerCreate, CustomerUpdate, CustomerResponse
from .contact import ContactCreate, ContactResponse
from .conversation import ConversationCreate, ConversationResponse
from .agent import AgentMiningRequest, AgentEnrichRequest, AgentScoreRequest, AgentSuggestRequest

__all__ = [
    "CustomerCreate",
    "CustomerUpdate",
    "CustomerResponse",
    "ContactCreate",
    "ContactResponse",
    "ConversationCreate",
    "ConversationResponse",
    "AgentMiningRequest",
    "AgentEnrichRequest",
    "AgentScoreRequest",
    "AgentSuggestRequest",
]
