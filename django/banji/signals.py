from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
# 替换为你的模型类（比如你的模型叫 Permission，就从 .models import Permission）
from .models import Uuid_class
from .tasks import send_sync_message


# ========== 监听模型保存事件（新增/更新） ==========
@receiver(post_save, sender=Uuid_class)
def handle_model_save(sender, instance, created, **kwargs):
    """
    模型保存后触发：
    - created=True：新增数据
    - created=False：更新数据
    """
    # 1. 构造要同步的数据（和你的模型字段对应）
    print(instance.uuid)
    sync_data = {
        'id': instance.id,
        'quanxian': instance.quanxian,
        # UUID 转字符串（JSON 无法序列化 UUID 对象）
        'class_uuid': str(instance.class_uuid.class_uuid) if instance.class_uuid else None,
        'uuid': str(instance.uuid.uuid) if instance.uuid else None,
        'username': instance.username,
        'classname': instance.classname,
    }

    # 2. 判断操作类型
    operation = 'create' if created else 'update'

    # 3. 异步发送消息（delay() 表示交给 Celery 异步执行）
    send_sync_message.delay(operation, sync_data)


# ========== 监听模型删除事件 ==========
@receiver(post_delete, sender=Uuid_class)
def handle_model_delete(sender, instance, **kwargs):
    """模型删除后触发"""
    # 删除只需要同步 id 即可
    sync_data = {'id': instance.id}
    send_sync_message.delay('delete', sync_data)


def update_mq(filter_kwargs, update_kwargs):
    """
    批量更新 Uuid_class 并同步 MQ 消息
    :param filter_kwargs: 筛选条件，如 {'uuid': uuid}
    :param update_kwargs: 更新字段，如 {'username': uname}
    :return: 更新的记录数
    """
    # 1. 先查询出要更新的所有实例（用于构造同步数据）
    instances = Uuid_class.objects.filter(**filter_kwargs)

    # 2. 执行批量更新
    updated_count = instances.update(**update_kwargs)

    # 3. 如果有更新的数据，构造同步消息并发送
    if updated_count > 0:
        # 重新查询更新后的实例（确保拿到最新数据）
        updated_instances = Uuid_class.objects.filter(**filter_kwargs)

        # 批量发送同步消息
        for instance in updated_instances:
            sync_data = {
                'id': instance.id,
                'quanxian': instance.quanxian,
                'class_uuid': str(instance.class_uuid.class_uuid) if instance.class_uuid else None,
                'uuid': str(instance.uuid.uuid) if instance.uuid else None,
                'username': instance.username,
                'classname': instance.classname,
            }
            # 异步发送更新消息
            send_sync_message.delay('update', sync_data)

    return updated_count