from django.db import models

from base.models.base import AbstractBaseModel


class Topic(AbstractBaseModel):
    name = models.CharField(max_length=255)
