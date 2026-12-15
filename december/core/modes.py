
from enum import Enum


class IntelligenceMode(str, Enum):

    REFLEX = "reflex"
    COGNITIVE = "cognitive"


class RoutingMode(str, Enum):

    AUTO = "auto"
    REFLEX = "reflex"
    COGNITIVE = "cognitive"