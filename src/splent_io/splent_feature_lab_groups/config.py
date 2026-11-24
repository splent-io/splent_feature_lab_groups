"""lab_groups configuration.

LAB_GROUPS_ROOTS: the folders under which a group's data may be on the
machines, comma separated. The portal refuses any other path; each
machine's agent checks it again against its own SPARK_SESSIONS_SHARED_ROOTS
and mounts nothing else.
"""

import os


def inject_config(app):
    app.config.update(
        {
            "LAB_GROUPS_ROOTS": os.getenv(
                "LAB_GROUPS_ROOTS", "/datos,/warehouse/datos"
            ),
        }
    )
