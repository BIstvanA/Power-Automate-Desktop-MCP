"""Validated skill registry with source and installed-package resource discovery."""
from __future__ import annotations
import json
from pathlib import Path
from pad_intelligence.skills.contracts import SkillManifest


class SkillRegistry:
    def __init__(self, roots=None):
        self.roots = [Path(root) for root in (roots if roots is not None else [])]
        self.package_file = Path(__file__).resolve().parents[1] / "skill_assets" / "skills.json"
        self._package_skills = {}

    def discover(self):
        found, self._package_skills = {}, {}
        if self.package_file.is_file():
            payload = json.loads(self.package_file.read_text(encoding="utf-8"))
            if payload.get("version") != 1 or not isinstance(payload.get("skills"), list):
                raise ValueError("Invalid packaged skill registry format")
            for item in payload["skills"]:
                manifest = SkillManifest.model_validate(item["manifest"])
                if manifest.name in found: raise ValueError(f"Duplicate packaged skill: {manifest.name}")
                self._package_skills[manifest.name] = item.get("instructions", "")
                found[manifest.name] = manifest
        for root in self.roots:
            if not root.exists(): continue
            for path in sorted(root.glob("*/*/manifest.json")):
                manifest = SkillManifest.model_validate(json.loads(path.read_text(encoding="utf-8")))
                if manifest.name in found:
                    if found[manifest.name].model_dump(mode="json") == manifest.model_dump(mode="json"):
                        continue
                    raise ValueError(f"Conflicting duplicate skill name: {manifest.name}")
                if not (path.parent / "SKILL.md").is_file():
                    raise FileNotFoundError(f"SKILL.md missing for {manifest.name}")
                found[manifest.name] = manifest
        self._validate_dependencies(found)
        return found

    @staticmethod
    def _validate_dependencies(catalog):
        for name, manifest in catalog.items():
            missing = sorted(set(manifest.dependencies) - set(catalog))
            if missing: raise ValueError(f"Skill {name} has missing dependencies: {missing}")
        visiting, visited = set(), set()
        def visit(name):
            if name in visiting: raise ValueError(f"Skill dependency cycle at {name}")
            if name in visited: return
            visiting.add(name)
            for dependency in sorted(catalog[name].dependencies): visit(dependency)
            visiting.remove(name); visited.add(name)
        for name in sorted(catalog): visit(name)

    def load_instructions(self, name):
        self.discover()
        if name in self._package_skills: return self._package_skills[name]
        for root in self.roots:
            if not root.exists(): continue
            for path in sorted(root.glob("*/*/manifest.json")):
                if json.loads(path.read_text(encoding="utf-8")).get("name") == name:
                    return (path.parent / "SKILL.md").read_text(encoding="utf-8")
        raise KeyError(f"Unknown skill: {name}")

    def resolve(self, requested):
        catalog = self.discover()
        ordered, visiting, visited = [], set(), set()
        def visit(name):
            if name in visiting: raise ValueError(f"Skill dependency cycle at {name}")
            if name in visited: return
            if name not in catalog: raise KeyError(f"Unknown skill: {name}")
            visiting.add(name)
            for dependency in sorted(catalog[name].dependencies): visit(dependency)
            visiting.remove(name); visited.add(name); ordered.append(catalog[name])
        for name in requested: visit(name)
        return ordered
