from splent_framework.repositories.BaseRepository import BaseRepository

from splent_io.splent_feature_lab_groups.models import LabGroupFolder


class LabGroupFolderRepository(BaseRepository):
    def __init__(self):
        super().__init__(LabGroupFolder)

    def of_groups(self, group_ids):
        if not group_ids:
            return []
        return (
            self.model.query.filter(self.model.workgroup_id.in_(list(group_ids)))
            .order_by(self.model.name)
            .all()
        )

    def in_name_order(self):
        return self.model.query.order_by(self.model.name).all()

    def by_name(self, name):
        return self.model.query.filter_by(name=name).first()
