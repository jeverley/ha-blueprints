"""
Tests for `automation_name`, the name CCA puts in its log messages and logbook entries.

The configuration error messages used to read `{{ friendly_name }}`, a variable the
blueprint never defined, so Home Assistant logged "Cover Control Automation ()" and a
template warning. The message tests passed `friendly_name` themselves, which hid it.
The logbook entries read `this.attributes.friendly_name`, an attribute Home Assistant
2026.11 announced it will deprecate. Both now read one variable, which uses
`entity_name()` where it exists and falls back to the attribute on older releases.
"""
import re
import types

import jinja2

from test_restart_recovery import BLUEPRINT_PATH, _env, _top_var

ENTITY_ID = "automation.bedroom_blind_control"
NAME = "Bedroom Blind control"


def _this(attributes: dict | None = None):
    return types.SimpleNamespace(entity_id=ENTITY_ID, attributes=attributes or {})


def _render_name(env: jinja2.Environment, this) -> str:
    return env.from_string(_top_var("automation_name")).render(this=this).strip()


def test_entity_name_is_used_when_home_assistant_has_it():
    env = _env()
    env.globals["entity_name"] = lambda entity_id: NAME if entity_id == ENTITY_ID else None
    assert _render_name(env, _this({"friendly_name": "stale attribute"})) == NAME


def test_older_releases_fall_back_to_the_friendly_name_attribute():
    assert _render_name(_env(), _this({"friendly_name": NAME})) == NAME


def test_the_entity_id_is_the_last_resort():
    assert _render_name(_env(), _this()) == ENTITY_ID


def test_no_template_reads_friendly_name_outside_the_fallback():
    """Each place that names the automation must use `automation_name`, so a template
    can neither reference an undefined variable nor depend on the deprecated attribute."""
    text = BLUEPRINT_PATH.read_text(encoding="utf-8")
    uses = [m.group(0) for m in re.finditer(r"[\w.]*friendly_name", text)]
    assert uses == ["this.attributes.friendly_name"]
    assert "this.attributes.friendly_name" in _top_var("automation_name")
