from base.models._timestamp import Timestamp
from base.models._uuid import UUIDPrimaryKey


class AbstractBaseModel(UUIDPrimaryKey, Timestamp):
    class Meta(UUIDPrimaryKey.Meta, Timestamp.Meta):
        abstract = True
