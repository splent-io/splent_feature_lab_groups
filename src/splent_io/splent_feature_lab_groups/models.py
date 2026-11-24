"""A folder a workgroup shares with its people's sessions, read only: where it
is on the machines, the name it takes in ~/groups, and which machines have
it."""

from splent_framework.db import db

from splent_io.splent_feature_auth.models import utcnow


class LabGroupFolder(db.Model):
    __tablename__ = "lab_group_folder"

    id = db.Column(db.Integer, primary_key=True)
    workgroup_id = db.Column(
        db.Integer,
        db.ForeignKey("workgroup.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    #: ~/groups/<name> in a session; one name for one folder, site wide, so
    #: that two groups of the same person never clash.
    name = db.Column(db.String(40), nullable=False, unique=True)
    #: Where it is on the machines (an absolute path under LAB_GROUPS_ROOTS).
    path = db.Column(db.String(255), nullable=False)
    label = db.Column(db.String(120), nullable=False, default="")
    #: The machines that have it ("1", "1,2"); empty, every machine.
    nodes = db.Column(db.String(60), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    workgroup = db.relationship("Workgroup")

    @property
    def node_list(self) -> list[int]:
        return sorted({int(n) for n in self.nodes.split(",") if n.strip().isdigit()})

    def on(self, node) -> bool:
        """Whether the machine ``node`` has it."""
        return not self.node_list or node in self.node_list

    def __repr__(self):
        return f"LabGroupFolder<{self.name} {self.path}>"
