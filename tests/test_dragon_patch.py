"""Dragon patch (2026-12): 70% base success and Challenge Success."""

import pytest

from src import config, gear, trials


def test_success_uses_the_70_percent_base():
    assert config.SUCCESS_BASE == 0.7
    # on level: 0.7 * (1 + 0 + 0.1)
    assert trials.success(100, 1, 0.1) == pytest.approx(0.77)
    # 10 under: 0.7 * (1 - 0.10 + 0.1)
    assert trials.success(90, 1, 0.1) == pytest.approx(0.70)


def test_tools_carry_challenge_success_from_the_test_dump():
    speed, succ = trials.tool_bonus("Milking", "Celestial Brush", 7)
    assert speed == pytest.approx(1.05 + 9.1 * 0.021)
    assert succ == pytest.approx(0.14 + 9.1 * 0.0028)
    # An enhancer keeps its enhancing success and adds Challenge Success [U].
    _, succ = trials.tool_bonus("Enhancing", "Holy Enhancer", 7)
    assert succ == pytest.approx(0.036 + 9.1 * 0.00072 + 0.12 + 9.1 * 0.0024)


def test_garment_challenge_success_resolves_per_skill():
    ch = gear._item_channels("/items/dairyhands_top")
    assert ch["Milking"]["success"] == (0.05, 0.001)
    ch = gear._item_channels("/items/chance_cape_refined")
    assert ch["Bell Farming"]["success"] == (0.0232, 0.00232)
    assert ch["Enhancing"]["success"] == (0.0232, 0.00232)


@pytest.mark.parametrize("tools", [True, False])
def test_calibrate_mirror_matches_trials(tools):
    """calibrate re-derives member_bonuses; with Challenge Success it must still BE it."""
    from research import calibrate
    from tests.test_calibrate import _prepared, _roster_member

    member = _roster_member(tools=tools)
    for skill in ("Milking", "Enhancing", "C.Smithing", "Bell Farming"):
        bl = trials.guild_building_skill_levels(skill)
        want = trials._prepare_member(member, skill, bl)
        assert _prepared(member, skill, calibrate.Sources())[0] == want, skill
        if tools:
            assert want[1] > 0.0, skill   # the tool's Challenge Success reached success


# --- the Explorer's pieces (test dump 2026-12-22) ---------------------------
_COVERS = {"boots": ("Foraging", "Milking", "Woodcutting"), "gloves": ("Bell Farming", "Enhancing"),
           "hat": ("Brewing", "Cooking"), "watch": ("C.Smithing", "Crafting", "Tailoring")}


def _wearing(gear_cell, tools=False):
    from tests.test_calibrate import _roster_member

    member = _roster_member(tools=tools)
    member.gear = gear_cell
    member.gear_bonuses = gear.resolve(member, gear.ImputationStats(guild_key="sc"))
    return member


def test_explorers_pieces_carry_the_dump_values():
    assert gear.item_terms("/items/explorers_boots", "Milking", 7) == pytest.approx({
        "efficiency": 0.15 + 9.1 * 0.003, "success": 0.06 + 9.1 * 0.0012,
        "double": 0.02 + 9.1 * 0.0004})
    assert gear.item_terms("/items/explorers_gloves_refined", "Enhancing", 0) == pytest.approx({
        "speed": 0.162, "success": 0.0648, "double": 0.0216})


@pytest.mark.parametrize("piece", sorted(_COVERS))
def test_a_worn_explorers_piece_beats_the_old_one_and_doubles_its_skills(piece):
    hrid = f"/items/explorers_{piece}"
    bare = _wearing({}).gear_bonuses
    worn = _wearing({hrid: 7}).gear_bonuses
    for skill in _COVERS[piece]:
        assert worn[skill][2] > bare[skill][2], skill
        assert worn[skill][3] - bare[skill][3] == pytest.approx(0.02 + 9.1 * 0.0004), skill


def test_double_progress_is_generic_so_pieces_stack_across_slots():
    """Boots add nothing else to Cooking, but their double progress joins the hat's."""
    boots = _wearing({"/items/explorers_boots": 0}).gear_bonuses["Cooking"]
    bare = _wearing({}).gear_bonuses["Cooking"]
    assert boots[:3] == bare[:3] and boots[3] == pytest.approx(0.02)
    both = _wearing({"/items/explorers_boots": 0, "/items/explorers_hat": 0}).gear_bonuses["Cooking"]
    assert both[3] == pytest.approx(0.04)


def test_an_unseen_explorers_piece_is_never_assumed():
    """Its hat and watch sort before the old pieces, so candidates[0] would grant them to all."""
    for skill, (_, _, success, double) in _wearing(None).gear_bonuses.items():
        assert double == 0.0, skill
        assert success == pytest.approx(config.FAMILY_CHALLENGE_PLUS7 + config.CAPE_CHALLENGE_PLUS3
                                        + 2 * config.GARMENT_CHALLENGE_PLUS7), skill


@pytest.mark.parametrize("skill,piece", [("Milking", "boots"), ("Crafting", "watch"), ("Enhancing", "gloves")])
def test_double_progress_reaches_the_rate_and_the_calibrate_mirror(monkeypatch, skill, piece):
    from research import calibrate
    from tests.test_calibrate import _prepared

    monkeypatch.setattr(config, "GEAR_SOURCE_ENABLED", True)
    member = _wearing({f"/items/explorers_{piece}": 7})
    want = trials._prepare_member(member, skill, trials.guild_building_skill_levels(skill))
    community = config.COMMUNITY_GATHERING_BUFF_DOUBLE if skill in config.GATHERING_SKILLS else 0.0
    assert want[3] == pytest.approx(1 + community + 0.02 + 9.1 * 0.0004)
    assert _prepared(member, skill, calibrate.Sources())[0] == want
