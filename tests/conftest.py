import pytest

from src import identity


@pytest.fixture
def pre_dragon(monkeypatch):
    """The pre-Dragon-patch trial model (80% base, no Challenge Success), for the
    goldens and scenarios whose fixtures were tuned to it. Adding 0.0 is exact, so
    the old numbers come back bit for bit."""
    from src import config

    monkeypatch.setattr(config, "SUCCESS_BASE", 0.8)
    monkeypatch.setattr(config, "CHALLENGE_SUCCESS_SCALE", 0.0)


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
