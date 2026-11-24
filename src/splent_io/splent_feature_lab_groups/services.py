"""What a workgroup shares with its people's sessions: folders of data, read
only, in ~/groups.

An administrator says, on the group's page, where a folder is on the
machines (under LAB_GROUPS_ROOTS) and which machines have it. Then:

- a session of anyone in the group mounts it read only as ~/groups/<name>,
  on a machine that has it (lab_sessions' register_shared_folders; the
  machine's agent checks the path again against its own roots);
- their bookings go to a machine that has it when they fit (reservations'
  register_node_preference);
- the group's page says what the group shares (workgroups'
  register_group_section).
"""

import posixpath
import re

from flask import current_app, render_template
from flask_babel import gettext as _
from markupsafe import Markup
from splent_framework.db import db
from splent_framework.services.BaseService import BaseService

from splent_io.splent_feature_lab_groups.models import LabGroupFolder
from splent_io.splent_feature_lab_groups.repositories import LabGroupFolderRepository

#: The name a folder takes in ~/groups (what the agent accepts too).
NAME = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")


def roots(app=None) -> list[str]:
    raw = str((app or current_app).config.get("LAB_GROUPS_ROOTS") or "")
    return [r.strip().rstrip("/") for r in raw.split(",") if r.strip().startswith("/")]


def under_roots(path: str, allowed) -> bool:
    return any(path == r or path.startswith(r + "/") for r in allowed)


def _groups_of(user):
    from splent_io.splent_feature_workgroups.services import WorkgroupsService

    return WorkgroupsService().groups_of(user)


def _node_names():
    from splent_io.splent_feature_reservations.services import node_names

    return node_names()


class LabGroupsService(BaseService):
    def __init__(self):
        super().__init__(LabGroupFolderRepository())

    def folders_of(self, group):
        return self.repository.of_groups([group.id])

    def add_folder(self, group, name, path, label="", nodes=()):
        """Share ``path`` with ``group`` as ~/groups/<name>. Returns
        (folder, []) or (None, [reasons])."""
        name = (name or "").strip().lower() or group.slug
        path = (path or "").strip()
        errors = []
        if not NAME.match(name):
            errors.append(
                _(
                    "The name in ~/groups takes lower case letters, digits, hyphens "
                    "and underscores, 40 at most."
                )
            )
        elif self.repository.by_name(name) is not None:
            errors.append(_("Another folder is called %(name)s already.", name=name))
        clean = posixpath.normpath(path) if path else ""
        allowed = roots()
        if not path.startswith("/") or ".." in path.split("/"):
            errors.append(_("Write the folder's full path on the machines."))
        elif not under_roots(clean, allowed) or clean in allowed:
            errors.append(
                _(
                    "The folder has to be inside %(roots)s.",
                    roots=", ".join(allowed) or "—",
                )
            )
        count = len(_node_names())
        chosen = sorted({int(n) for n in nodes if str(n).isdigit()})
        if any(n < 1 or n > count for n in chosen):
            errors.append(_("That machine does not exist."))
        if errors:
            return None, errors
        folder = LabGroupFolder(
            workgroup_id=group.id,
            name=name,
            path=clean,
            label=(label or "").strip()[:120],
            # Every machine chosen is the same as none: every machine.
            nodes="" if len(chosen) in (0, count) else ",".join(map(str, chosen)),
        )
        db.session.add(folder)
        db.session.commit()
        return folder, []

    def remove_folder(self, group, folder_id):
        folder = db.session.get(LabGroupFolder, folder_id)
        if folder is None or folder.workgroup_id != group.id:
            return [_("That folder is not the group's.")]
        db.session.delete(folder)
        db.session.commit()
        return []

    # -- for the other features ---------------------------------------------

    def folders_for(self, user):
        """The folders the groups of ``user`` share."""
        groups = _groups_of(user)
        return self.repository.of_groups([g.id for g in groups])

    def shared_with(self, r):
        """For lab_sessions: what the booking ``r`` gets in ~/groups, on its
        machine."""
        if r is None or r.user is None or not r.node_list:
            return []
        node = r.node_list[0]
        allowed = roots()
        return [
            {
                "name": f.name,
                "path": f.path,
                "label": f"{f.workgroup.name}: {f.label}"
                if f.label
                else f.workgroup.name,
            }
            for f in self.folders_for(r.user)
            if f.on(node) and under_roots(f.path, allowed)
        ]

    def preferred_nodes(self, user):
        """For reservations: the machines that have the data of the groups of
        ``user`` (none when every machine has it, or there is none)."""
        out = set()
        for f in self.folders_for(user):
            out |= set(f.node_list)
        return out


def group_section(group, viewer):
    """For workgroups: what the group shares with its sessions."""
    from flask_login import current_user

    from splent_io.splent_feature_lab_groups.forms import ActionForm
    from splent_io.splent_feature_workgroups.services import is_admin

    folders = LabGroupsService().folders_of(group)
    admin = is_admin(viewer)
    if not folders and not admin:
        return None
    names = _node_names()
    html = render_template(
        "lab_groups/_section.html",
        group=group,
        folders=folders,
        admin=admin,
        names=names,
        roots=roots(),
        action_form=ActionForm(),
        viewer=viewer or current_user,
        where=lambda f: ", ".join(names[n - 1] for n in f.node_list if n <= len(names))
        or _("every machine"),
    )
    # A template's output is safe HTML; said so, the group's page shows it.
    return Markup(html)
