from django.db import models
from django.db.models import JSONField
from login_zhuce.models import Users
# Create your models here.
import uuid
class Class_massages(models.Model):
    class_uuid = models.UUIDField(primary_key=True, editable=False,default=uuid.uuid4 )
    picture = models.BinaryField(null=True)
    class_name = models.CharField(max_length=255)
    persons = JSONField(null=True)
    gonggao = models.CharField(max_length=255,null=True)

    class Meta:
        db_table = 'class_massages'
        verbose_name = "班级信息"
        verbose_name_plural = "班级信息"

    def __str__(self):
        return self.class_name

class Uuid_class(models.Model):
    id = models.AutoField(primary_key=True)
    uuid = models.ForeignKey(
        to= Users,
        on_delete=models.CASCADE,
        verbose_name='用户uuid',
        related_name = "user_class_relations",
        db_column = 'uuid'
    )
    class_uuid = models.ForeignKey(
        to = Class_massages,
        on_delete=models.CASCADE,
        verbose_name='班级uuid',
        related_name="class_user_relations",
        db_column = 'class_uuid'
    )
    quanxian =models.CharField(max_length=100)

    username = models.CharField(max_length=100,null=True)
    classname = models.CharField(max_length=100,null=True)

    class Meta:
        db_table = "user_class"  # 指定数据库表名
        verbose_name = "用户-班级关联"
        verbose_name_plural = "用户-班级关联"
        # 核心约束：保证一个用户只能关联一个班级一次（避免重复关联）
        unique_together = ("uuid", "class_uuid")

    def __str__(self):
        return f"{self.uuid.email} - {self.class_uuid.class_name}"
