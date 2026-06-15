from dataclasses import dataclass
from typing import Dict, List, Any, Callable

# Describes a single supported action
@dataclass
class ActionSpec:
    name: str
    description: str
    required_fields: List[str]
    optional_fields: List[str]
    planner: Callable[[Dict[str, Any], str], Any]
