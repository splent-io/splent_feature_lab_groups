"""Alembic migration environment for splent_feature_lab_groups."""

from splent_io.splent_feature_lab_groups import models  # noqa
from splent_framework.migrations.feature_env import run_feature_migrations

FEATURE_NAME = "splent_feature_lab_groups"
FEATURE_TABLES = {"lab_group_folder"}

run_feature_migrations(FEATURE_NAME, FEATURE_TABLES)
