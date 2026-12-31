"""lab_groups' part of a group's page, which goes in through workgroups'
register_group_section (see __init__.py): it adds no template hook."""

from flask import render_template
from flask_babel import gettext as _
from flask_login import current_user
from markupsafe import Markup

from splent_io.splent_feature_lab_groups.forms import ActionForm
from splent_io.splent_feature_lab_groups.services import LabGroupsService, roots


def group_section(group, viewer):
    """For workgroups: what the group shares with its sessions."""
    from splent_io.splent_feature_reservations.services import node_names
    from splent_io.splent_feature_workgroups.services import is_admin

    folders = LabGroupsService().folders_of(group)
    admin = is_admin(viewer)
    if not folders and not admin:
        return None
    names = node_names()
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
