from splent_framework.fixtures.fixtures import *  # noqa: F401,F403

import pytest

from splent_framework.db import db
from splent_io.splent_feature_auth.models import User


@pytest.fixture(autouse=True)
def lab(test_app, monkeypatch):
    """Two machines of 110 GB, no approval, the default roots, and the pages
    in English whatever the product under test serves by default."""
    for key, value in {
        "RESERVATIONS_NODES": "Spark 1,Spark 2",
        "RESERVATIONS_NODE_MEMORY_GB": 110,
        "RESERVATIONS_APPROVAL": "never",
        "RESERVATIONS_MAX_ACTIVE": 5,
        "RESERVATIONS_TIMEZONE": "Europe/Madrid",
        "LAB_GROUPS_ROOTS": "/datos,/warehouse/datos",
        "NODE_MONITOR_TOKEN": "agent-token-for-tests",
    }.items():
        monkeypatch.setitem(test_app.config, key, value)
    supported = test_app.config.get("BABEL_SUPPORTED_LOCALES") or ["en"]
    if isinstance(supported, str):
        supported = [code.strip() for code in supported.split(",") if code.strip()]
    if "en" not in supported:
        supported = [*supported, "en"]
    monkeypatch.setitem(test_app.config, "BABEL_SUPPORTED_LOCALES", list(supported))
    monkeypatch.setitem(test_app.config, "BABEL_DEFAULT_LOCALE", "en")
    # The product may bring a model checker; these tests give the RAM by hand.
    from splent_io.splent_feature_reservations import registry

    monkeypatch.setattr(registry, "_resolvers", [])
    monkeypatch.setattr(registry, "_normalizers", [])
    # What lab_sessions tells the machines about a person's storage is not
    # these tests' business (and lab_storage may not be in the app).
    from splent_io.splent_feature_lab_sessions import services as lab_sessions

    monkeypatch.setattr(lab_sessions, "_storage_account", lambda user: (None, None))


@pytest.fixture
def people(test_client):
    def make(*emails, **roles):
        ids = {}
        with test_client.application.app_context():
            pairs = [(e, "user") for e in emails] + list(roles.values())
            for email, role in pairs:
                user = User(email=email, active=True, role=role)
                user.set_password("test1234")
                db.session.add(user)
                db.session.commit()
                ids[email] = user.id
        return ids

    return make
