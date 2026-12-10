"""The house's test of a fork with no tests of its own, written into each build by Humper/homelab's forks job
(forks/README.md there, "Tests"): each custom integration the fork holds loads in Home Assistant as Home Assistant
loads it, its component, its config flow and each of its platforms, with nothing Home Assistant says of it as it
does deprecated, which stops working in a coming release (#5352)."""

import logging
from pathlib import Path

import pytest
from homeassistant.const import Platform
from homeassistant.loader import async_get_integration

# The fork's own custom_components, imported before Home Assistant's test configuration puts its own directory, which
# holds a package of that name, on the path: Home Assistant finds custom integrations in the one imported.
import custom_components  # noqa: F401, E402

pytest_plugins = ["pytest_homeassistant_custom_component"]

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ROOT / "custom_components"
DOMAINS = sorted(p.name for p in PACKAGES.iterdir() if (p / "manifest.json").is_file())


def test_the_fork_holds_an_integration():
    assert DOMAINS, f"no custom integration in {PACKAGES}"


@pytest.mark.parametrize("domain", DOMAINS)
async def test_it_loads(hass, enable_custom_integrations, domain, caplog):
    """`enable_custom_integrations` has Home Assistant load the fork's, as from its configuration directory."""
    caplog.set_level(logging.WARNING)
    integration = await async_get_integration(hass, domain)
    await integration.async_get_component()
    package = PACKAGES / domain
    platforms = [p.value for p in Platform if (package / f"{p.value}.py").is_file() or (package / p.value).is_dir()]
    if integration.config_flow:
        platforms.append("config_flow")
    for name in platforms:
        await integration.async_get_platform(name)
    deprecated = [r.getMessage() for r in caplog.records
                  if "deprecated" in r.getMessage().lower() and domain in r.getMessage()]
    assert not deprecated, "\n".join(deprecated)
