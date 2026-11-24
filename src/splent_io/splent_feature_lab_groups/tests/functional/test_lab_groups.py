"""A group's folders: an administrator shares them on the group's page, its
people's sessions mount them read only, and their bookings go where the data
is."""

from datetime import datetime, timedelta, timezone

import pytest

from splent_framework.db import db
from splent_framework.helpers.test_helpers_auth import login
from splent_io.splent_feature_lab_groups.models import LabGroupFolder
from splent_io.splent_feature_reservations.models import CONFIRMED, Reservation

BOSS = ("boss@us.es", "admin")
TOKEN = "agent-token-for-tests"


def _as(client, email):
    client.get("/logout")
    login(client, email, "test1234")


def _cpath(client, people, *members):
    """cpath, led by jorge@us.es, with ``members``; signed in as the boss."""
    ids = people("jorge@us.es", *members, boss=BOSS)
    _as(client, "boss@us.es")
    client.post(
        "/admin/workgroups",
        data={
            "name": "Computational pathology",
            "slug": "cpath",
            "lead": "jorge@us.es",
        },
    )
    for email in members:
        client.post("/workgroups/cpath/members", data={"email": email})
    return ids


def _share(client, path="/datos/cpath", name="", nodes=("1",), label="Slides"):
    return client.post(
        "/workgroups/cpath/lab-folders",
        data={"path": path, "name": name, "label": label, "nodes": list(nodes)},
        follow_redirects=True,
    )


def _folders(client):
    with client.application.app_context():
        return [
            (f.name, f.path, f.nodes, f.label)
            for f in LabGroupFolder.query.order_by(LabGroupFolder.id)
        ]


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def _booking_on(client, user_id, nodes="1", mode="code"):
    with client.application.app_context():
        r = Reservation(
            user_id=user_id,
            model="PyTorch",
            memory_gb=32,
            mode=mode,
            nodes=nodes,
            status=CONFIRMED,
            start=_now() - timedelta(minutes=5),
            end=_now() + timedelta(hours=2),
        )
        db.session.add(r)
        db.session.commit()
        return r.id


def _agent(client, node):
    return client.get(
        f"/sessions/api/node/{node}", headers={"Authorization": f"Bearer {TOKEN}"}
    ).get_json()


# -- sharing ----------------------------------------------------------------------


def test_an_administrator_shares_a_folder_on_the_groups_page(test_client, people):
    _cpath(test_client, people)
    html = _share(test_client).get_data(as_text=True)
    assert "The group&#39;s sessions will have ~/groups/cpath." in html
    assert _folders(test_client) == [("cpath", "/datos/cpath", "1", "Slides")]
    assert "<code>~/groups/cpath</code> · Slides" in html
    assert "On Spark 1" in html and "<code>/datos/cpath</code>" in html


def test_every_machine_ticked_is_every_machine(test_client, people):
    _cpath(test_client, people)
    _share(test_client, path="/warehouse/datos/cpath/", nodes=("1", "2"))
    assert _folders(test_client) == [("cpath", "/warehouse/datos/cpath", "", "Slides")]
    html = test_client.get("/workgroups/cpath").get_data(as_text=True)
    assert "On every machine" in html


@pytest.mark.parametrize(
    "path, name, nodes, reason",
    [
        ("/etc", "", ("1",), "has to be inside /datos, /warehouse/datos"),
        ("/datos", "", ("1",), "has to be inside"),
        ("/datos/../etc", "", ("1",), "full path"),
        ("datos/cpath", "", ("1",), "full path"),
        ("/datosx/cpath", "", ("1",), "has to be inside"),
        ("/datos/cpath", "Bad Name", ("1",), "lower case letters"),
        ("/datos/cpath", "", ("3",), "That machine does not exist."),
    ],
)
def test_what_cannot_be_shared_says_why(test_client, people, path, name, nodes, reason):
    _cpath(test_client, people)
    html = _share(test_client, path=path, name=name, nodes=nodes).get_data(as_text=True)
    assert reason in html
    assert _folders(test_client) == []


def test_two_folders_never_share_a_name(test_client, people):
    _cpath(test_client, people)
    _share(test_client)
    html = _share(test_client, path="/datos/other").get_data(as_text=True)
    assert "Another folder is called cpath already." in html
    _share(test_client, path="/datos/other", name="cpath-extra")
    assert [f[0] for f in _folders(test_client)] == ["cpath", "cpath-extra"]


def test_only_administrators_share_or_stop_sharing(test_client, people):
    _cpath(test_client, people, "ada@us.es")
    _share(test_client)
    folder = _folders(test_client)
    for who in ("jorge@us.es", "ada@us.es"):  # the lead is not enough
        _as(test_client, who)
        assert _share(test_client, path="/datos/x", name="x").status_code in (200, 403)
        assert _folders(test_client) == folder
        with test_client.application.app_context():
            fid = LabGroupFolder.query.first().id
        assert test_client.post(
            f"/workgroups/cpath/lab-folders/{fid}/delete"
        ).status_code in (
            302,
            403,
        )
        assert _folders(test_client) == folder


def test_the_people_see_what_the_group_shares_without_the_path(test_client, people):
    _cpath(test_client, people, "ada@us.es")
    _share(test_client)
    _as(test_client, "ada@us.es")
    html = test_client.get("/workgroups/cpath").get_data(as_text=True)
    assert "Data in the sessions" in html and "<code>~/groups/cpath</code>" in html
    assert "/datos/cpath" not in html and "Share a folder" not in html


def test_stopping_sharing_takes_it_away(test_client, people):
    _cpath(test_client, people)
    _share(test_client)
    with test_client.application.app_context():
        fid = LabGroupFolder.query.first().id
    test_client.post(f"/workgroups/cpath/lab-folders/{fid}/delete")
    assert _folders(test_client) == []


# -- in the sessions ----------------------------------------------------------------


def test_a_session_of_the_group_mounts_its_folder_on_a_machine_that_has_it(
    test_client, people
):
    ids = _cpath(test_client, people, "ada@us.es")
    people("eve@us.es")
    _share(test_client, nodes=("1",))
    ada_here = _booking_on(test_client, ids["ada@us.es"], nodes="1")
    ada_there = _booking_on(test_client, ids["ada@us.es"], nodes="2")
    eve = _booking_on(test_client, _id(test_client, "eve@us.es"))
    one = {s["id"]: s for s in _agent(test_client, 1)["sessions"]}
    two = {s["id"]: s for s in _agent(test_client, 2)["sessions"]}
    assert one[ada_here]["shared"] == [{"name": "cpath", "path": "/datos/cpath"}]
    assert one[eve]["shared"] == []  # not in the group
    assert two[ada_there]["shared"] == []  # Spark 2 does not have it
    _as(test_client, "ada@us.es")
    html = test_client.get(f"/sessions/{ada_here}").get_data(as_text=True)
    assert "<code>~/groups/cpath</code> Computational pathology: Slides" in html


def _id(client, email):
    from splent_io.splent_feature_auth.models import User

    with client.application.app_context():
        return User.query.filter_by(email=email).first().id


def test_a_folder_moved_out_of_the_roots_is_not_mounted(
    test_client, people, test_app, monkeypatch
):
    ids = _cpath(test_client, people, "ada@us.es")
    _share(test_client)
    monkeypatch.setitem(test_app.config, "LAB_GROUPS_ROOTS", "/warehouse/datos")
    rid = _booking_on(test_client, ids["ada@us.es"], nodes="1")
    (session,) = [s for s in _agent(test_client, 1)["sessions"] if s["id"] == rid]
    assert session["shared"] == []


def test_the_groups_bookings_go_where_the_data_is(test_client, people):
    _cpath(test_client, people, "ada@us.es")
    people("eve@us.es")
    _share(test_client, nodes=("2",))
    start = (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%dT10:00")
    end = (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%dT12:00")
    for who in ("ada@us.es", "eve@us.es"):
        _as(test_client, who)
        test_client.post(
            "/book",
            data={
                "model": "m",
                "memory_gb": "20",
                "mode": "model",
                "start": start,
                "end": end,
            },
        )
    with test_client.application.app_context():
        placed = {r.user.email: r.nodes for r in Reservation.query.all()}
    assert placed == {"ada@us.es": "2", "eve@us.es": "1"}
