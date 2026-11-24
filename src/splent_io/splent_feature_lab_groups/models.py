from splent_framework.db import db


class LabGroups(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    def __repr__(self):
        return f"LabGroups<{self.id}>"
