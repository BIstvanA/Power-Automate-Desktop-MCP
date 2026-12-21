"""Runtime skill dispatch with truthful registration and invocation state."""
from pad_intelligence.skills.registry import SkillRegistry
from pad_intelligence.skills.contracts import SkillContext, SkillResult


class SkillDispatcher:
    def __init__(self, registry=None):
        self.registry = registry or SkillRegistry()
        self.handlers = {}

    def register(self, name, handler):
        if name in self.handlers: raise ValueError(f"Handler already registered: {name}")
        self.handlers[name] = handler

    def describe(self):
        return [{
            **manifest.model_dump(), "registered": True, "available": True,
            "implemented": manifest.name in self.handlers,
            "handler_registered": manifest.name in self.handlers,
            "instructions_available": True,
        } for manifest in self.registry.discover().values()]

    def load(self, names):
        return {manifest.name: self.registry.load_instructions(manifest.name)
                for manifest in self.registry.resolve(names)}

    def run(self, name, context: SkillContext):
        manifests = self.registry.discover()
        if name not in manifests:
            return SkillResult(skill=name, ok=False, errors=["Skill is not registered."])
        handler = self.handlers.get(name)
        if handler is None:
            return SkillResult(skill=name, ok=False, limitations=manifests[name].limitations,
                               errors=["No runtime handler registered."])
        try:
            result = handler(context)
            if isinstance(result, SkillResult): return result
            return SkillResult(skill=name, ok=True,
                data=result if isinstance(result, dict) else {"result": result})
        except (ValueError, TypeError, KeyError, OSError) as exc:
            return SkillResult(skill=name, ok=False, errors=[f"{type(exc).__name__}: {exc}"])
