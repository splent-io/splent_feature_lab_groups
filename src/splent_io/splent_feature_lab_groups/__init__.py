"""lab_groups: what a workgroup shares with its people's lab sessions.

A folder of data on the machines (say, /datos/my-team) that a group's
sessions have read only as ~/groups/<name>, on the machines that have it,
and that pulls their bookings to those machines when they fit. An
administrator sets it up on the group's page. See services.py.
"""

from splent_framework.blueprints.base_blueprint import create_blueprint
from splent_framework.services.service_locator import register_service

from splent_io.splent_feature_lab_groups.hooks import group_section
from splent_io.splent_feature_lab_groups.services import LabGroupsService

lab_groups_bp = create_blueprint(__name__)


def _shared_with(r):
    return LabGroupsService().shared_with(r)


def _preferred(user):
    return LabGroupsService().preferred_nodes(user)


def init_feature(app):
    from splent_io.splent_feature_lab_sessions.services import (
        register_shared_folders,
    )
    from splent_io.splent_feature_reservations.registry import (
        register_node_preference,
    )
    from splent_io.splent_feature_workgroups.services import register_group_section

    register_service(app, "LabGroupsService", LabGroupsService)
    register_shared_folders(_shared_with)
    register_node_preference(_preferred)
    register_group_section(group_section, order=50)


def inject_context_vars(app):
    return {}
