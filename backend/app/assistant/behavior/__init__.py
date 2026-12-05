"""Lee y valida behavior-agent/: prompts, política y acciones permitidas."""

from .actions import PLACEHOLDER, ActionDefinition, ActionParam
from .errors import InvalidBehavior
from .models import FIXED_REPLY_INTENTS, Behavior, CachePolicy, Limits, Messages, ModelPrice, Policy
from .prompt import build_recommendation_prompt, build_system_prompt
from .reader import load_behavior

__all__ = [
    "PLACEHOLDER",
    "FIXED_REPLY_INTENTS",
    "ActionDefinition",
    "ActionParam",
    "Behavior",
    "CachePolicy",
    "InvalidBehavior",
    "Limits",
    "Messages",
    "ModelPrice",
    "Policy",
    "build_recommendation_prompt",
    "build_system_prompt",
    "load_behavior",
]
