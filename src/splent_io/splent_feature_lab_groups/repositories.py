from splent_io.splent_feature_lab_groups.models import LabGroups
from splent_framework.repositories.BaseRepository import BaseRepository


class LabGroupsRepository(BaseRepository):
    def __init__(self):
        super().__init__(LabGroups)
