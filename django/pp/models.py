from django.db import models
from login_zhuce.models import Users
from banji.models import Class_massages
class Class_uuid(models.Model):
    uuid = models.ForeignKey(
        to= Users,
        on_delete=models.CASCADE,
        verbose_name='用户uuid',
        related_name = "user_class_relations"
    )
    class_uuid = models.ForeignKey(
        to = Class_massages,
        on_delete=models.CASCADE,
        verbose_name='班级uuid',
        related_name="class_user_relations"
    )
    qunaxina =models.CharField(max_length=100)

    class Meta:
        db_table = "user_class"  # 指定数据库表名
        verbose_name = "用户-班级关联"
        verbose_name_plural = "用户-班级关联"
        # 核心约束：保证一个用户只能关联一个班级一次（避免重复关联）
        unique_together = ("uuid", "class_uuid")

    def __str__(self):
        return f"{self.uuid.email} - {self.class_uuid.class_name}"