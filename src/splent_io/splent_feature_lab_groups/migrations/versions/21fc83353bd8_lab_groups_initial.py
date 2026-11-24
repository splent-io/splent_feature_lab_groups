"""lab_groups initial

Revision ID: 21fc83353bd8
Revises:
Create Date: 2026-11-24 23:00:00.000000

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "21fc83353bd8"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "lab_group_folder",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("workgroup_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=40), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("label", sa.String(length=120), nullable=False),
        sa.Column("nodes", sa.String(length=60), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["workgroup_id"], ["workgroup.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index(
        op.f("ix_lab_group_folder_workgroup_id"),
        "lab_group_folder",
        ["workgroup_id"],
        unique=False,
    )


def downgrade():
    op.drop_index(
        op.f("ix_lab_group_folder_workgroup_id"), table_name="lab_group_folder"
    )
    op.drop_table("lab_group_folder")
