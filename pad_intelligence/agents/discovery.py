"""Full-catalog discovery specialist."""
from pad_intelligence.knowledge.capabilities import CapabilityRegistry

class DiscoveryAgent:
    def __init__(self, capabilities: CapabilityRegistry | None = None):
        self.capabilities = capabilities or CapabilityRegistry()

    def discover(self, request: str, *, pad_version: str | None = None, limit: int = 20) -> dict:
        return self.capabilities.discover(request, pad_version=pad_version, limit=limit)
