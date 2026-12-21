from pad_intelligence.skills.registry import SkillRegistry
from pad_intelligence.skills.dispatcher import SkillDispatcher
from pad_intelligence.skills.contracts import SkillContext, SkillManifest


def test_core_skills_are_packaged_registered_and_dependency_resolvable():
    registry = SkillRegistry(roots=[])
    names = {manifest.name for manifest in registry.resolve([
        "task-analyzer", "action-discovery", "flow-planner", "flow-validator",
        "authoring-strategy", "native-inspection-coordinator", "recovery-advisor", "evidence-reporter",
    ])}
    assert names == {
        "task-analyzer", "action-discovery", "flow-planner", "flow-validator",
        "authoring-strategy", "native-inspection-coordinator", "recovery-advisor", "evidence-reporter",
    }
    assert registry.load_instructions("flow-planner")


def test_dispatcher_reports_missing_handler_and_actual_invocation():
    dispatcher = SkillDispatcher(registry=SkillRegistry(roots=[]))
    missing = dispatcher.run("task-analyzer", SkillContext(request="test"))
    assert missing.ok is False
    dispatcher.register("task-analyzer", lambda context: {"analyzed": context.request})
    result = dispatcher.run("task-analyzer", SkillContext(request="do work"))
    assert result.ok is True
    assert result.data == {"analyzed": "do work"}



def test_skill_registry_rejects_missing_dependencies_and_cycles():
    missing = SkillManifest(name="alpha", description="alpha", dependencies=["absent"])
    import pytest
    with pytest.raises(ValueError, match="missing dependencies"):
        SkillRegistry._validate_dependencies({"alpha": missing})
    alpha = SkillManifest(name="alpha", description="alpha", dependencies=["beta"])
    beta = SkillManifest(name="beta", description="beta", dependencies=["alpha"])
    with pytest.raises(ValueError, match="cycle"):
        SkillRegistry._validate_dependencies({"alpha": alpha, "beta": beta})


def test_skill_describe_reports_handler_registration_not_manifest_claims():
    dispatcher = SkillDispatcher(registry=SkillRegistry(roots=[]))
    description = {item["name"]: item for item in dispatcher.describe()}
    assert description["task-analyzer"]["implemented"] is False
    dispatcher.register("task-analyzer", lambda context: {"ok": True})
    description = {item["name"]: item for item in dispatcher.describe()}
    assert description["task-analyzer"]["implemented"] is True
