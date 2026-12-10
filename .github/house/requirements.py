"""What the house's test of a fork with no tests of its own needs installed, written into each build by Humper/homelab's
forks job (forks/README.md there, "Tests"): each requirement of the fork's custom integrations' manifests, and of every
integration of Home Assistant's own each depends on, as Home Assistant installs them as it loads one, printed a line
each."""

import json
from pathlib import Path

import homeassistant.components

ROOT = Path(__file__).resolve().parents[2]
BUILT_IN = Path(homeassistant.components.__path__[0])


def manifest(path):
    return json.loads(path.read_text()) if path.is_file() else {}


def main():
    seen, wanted = set(), []
    todo = [manifest(p / "manifest.json") for p in sorted((ROOT / "custom_components").iterdir())]
    while todo:
        found = todo.pop()
        for requirement in found.get("requirements", []):
            if requirement not in wanted:
                wanted.append(requirement)
        for domain in [*found.get("dependencies", []), *found.get("after_dependencies", [])]:
            if domain not in seen:
                seen.add(domain)
                todo.append(manifest(BUILT_IN / domain / "manifest.json"))
    print("\n".join(wanted))


if __name__ == "__main__":
    main()
