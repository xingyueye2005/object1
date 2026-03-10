from django.db import models
import uuid

from django.db.models import JSONField


# Create your models here.
class Users(models.Model):
    uuid = models.UUIDField(primary_key=True, editable=False,default=uuid.uuid4)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=256)
    touxiang = models.BinaryField(null=True)
    basic_information = JSONField(null=True)
    add_information = JSONField(null=True)
    class_information = JSONField(null=True)

    class Meta:
        db_table = 'users'
        verbose_name = "用户"
        verbose_name_plural = "用户"
    def __str__(self):
        return self.email