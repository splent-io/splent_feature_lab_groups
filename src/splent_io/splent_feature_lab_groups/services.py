from splent_io.splent_feature_lab_groups.repositories import LabGroupsRepository
from splent_framework.services.BaseService import BaseService


class LabGroupsService(BaseService):
    def __init__(self):
        super().__init__(LabGroupsRepository())
