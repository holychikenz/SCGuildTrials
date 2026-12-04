import os

# The suite pins the LIVE trial model; tests/test_dragon_patch.py switches the Dragon
# patch on per test. Set before any src import, because config reads it at import.
os.environ.setdefault("GUILD_PATCH_DRAGON", "0")

import pytest

from src import identity


@pytest.fixture(autouse=True)
def _no_name_history_fetch(monkeypatch):
    """No test may reach Google for the Name History tab: header-only = observed,
    empty, silent. A test that wants history monkeypatches this again."""
    monkeypatch.setattr(
        identity,
        "fetch_name_history_csv",
        lambda tab: "Character Id,Name,Guild Id,First Seen,Last Seen\n",
    )


@pytest.fixture(autouse=True)
def _no_profiles_credentials(monkeypatch):
    """No test may read the private profiles endpoint, even on a machine that holds
    the credentials. A test that wants profiles monkeypatches this again."""
    from src import profiles

    monkeypatch.setattr(profiles, "load_credentials", lambda: None)
