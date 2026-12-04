"""Dragon patch (test server 2026-12-04): 70% base success and Challenge Success."""

import pytest

from src import config, gear, trials


def test_success_uses_the_70_percent_base(monkeypatch):
    monkeypatch.setattr(config, "SUCCESS_BASE", 0.7)
    # on level: 0.7 * (1 + 0 + 0.1)
    assert trials.success(100, 1, 0.1) == pytest.approx(0.77)
    # 10 under: 0.7 * (1 - 0.10 + 0.1)
    assert trials.success(90, 1, 0.1) == pytest.approx(0.70)


def test_tools_carry_challenge_success_from_the_test_dump(monkeypatch):
    monkeypatch.setattr(config, "PATCH_DRAGON", True)
    speed, succ = trials.tool_bonus("Milking", "Celestial Brush", 7)
    assert speed == pytest.approx(1.05 + 9.1 * 0.021)
    assert succ == pytest.approx(0.14 + 9.1 * 0.0028)
    # An enhancer keeps its enhancing success and adds Challenge Success [U].
    _, succ = trials.tool_bonus("Enhancing", "Holy Enhancer", 7)
    assert succ == pytest.approx(0.036 + 9.1 * 0.00072 + 0.12 + 9.1 * 0.0024)
    monkeypatch.setattr(config, "PATCH_DRAGON", False)
    assert trials.tool_bonus("Milking", "Celestial Brush", 7)[1] == 0.0


def test_garment_challenge_success_resolves_per_skill(monkeypatch):
    monkeypatch.setattr(config, "PATCH_DRAGON", True)
    ch = gear._item_channels("/items/dairyhands_top")
    assert ch["Milking"]["success"] == (0.05, 0.001)
    ch = gear._item_channels("/items/chance_cape_refined")
    assert ch["Bell Farming"]["success"] == (0.0232, 0.00232)
    assert ch["Enhancing"]["success"] == (0.0232, 0.00232)
    monkeypatch.setattr(config, "PATCH_DRAGON", False)
    assert "success" not in gear._item_channels("/items/dairyhands_top")["Milking"]


@pytest.mark.parametrize("tools", [True, False])
def test_calibrate_mirror_matches_trials_with_the_patch_on(monkeypatch, tools):
    """calibrate re-derives member_bonuses; with the patch on it must still BE it."""
    from research import calibrate
    from tests.test_calibrate import _prepared, _roster_member

    monkeypatch.setattr(config, "PATCH_DRAGON", True)
    member = _roster_member(tools=tools)
    for skill in ("Milking", "Enhancing", "C.Smithing", "Bell Farming"):
        bl = trials.guild_building_skill_levels(skill)
        want = trials._prepare_member(member, skill, bl)
        assert _prepared(member, skill, calibrate.Sources())[0] == want, skill
        if tools:
            assert want[1] > 0.0, skill   # the tool's Challenge Success reached success
