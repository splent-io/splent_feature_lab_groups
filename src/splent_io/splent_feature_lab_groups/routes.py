"""Adding and taking away a group's folders, from the group's page. Only
administrators: a folder is a path on the machines."""

from flask import abort, flash, redirect, request, url_for
from flask_babel import gettext as _
from splent_framework.decorators.decorators import role_required
from splent_framework.roles import ADMIN_ROLES

from splent_io.splent_feature_lab_groups import lab_groups_bp
from splent_io.splent_feature_lab_groups.forms import ActionForm
from splent_io.splent_feature_lab_groups.services import LabGroupsService


def _group(slug):
    from splent_io.splent_feature_workgroups.services import WorkgroupsService

    group = WorkgroupsService().by_slug(slug)
    if group is None:
        abort(404)
    if not ActionForm().validate_on_submit():
        abort(400)
    return group


@lab_groups_bp.route("/workgroups/<slug>/lab-folders", methods=["POST"])
@role_required(*ADMIN_ROLES)
def add_folder(slug):
    group = _group(slug)
    folder, errors = LabGroupsService().add_folder(
        group,
        request.form.get("name", ""),
        request.form.get("path", ""),
        request.form.get("label", ""),
        request.form.getlist("nodes"),
    )
    for e in errors:
        flash(e, "danger")
    if folder is not None:
        flash(
            _("The group's sessions will have ~/groups/%(name)s.", name=folder.name),
            "success",
        )
    return redirect(url_for("workgroups.group", slug=group.slug))


@lab_groups_bp.route(
    "/workgroups/<slug>/lab-folders/<int:folder_id>/delete", methods=["POST"]
)
@role_required(*ADMIN_ROLES)
def remove_folder(slug, folder_id):
    group = _group(slug)
    errors = LabGroupsService().remove_folder(group, folder_id)
    for e in errors:
        flash(e, "danger")
    if not errors:
        flash(_("The folder is no longer shared."), "success")
    return redirect(url_for("workgroups.group", slug=group.slug))
