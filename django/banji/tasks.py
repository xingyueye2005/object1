from celery import shared_task
import pika
import json
import uuid


# 【修改1：适配 vhost pp 的 RabbitMQ 连接】
def get_rabbitmq_channel():
    """创建 RabbitMQ 连接（适配 vhost pp）和通道，指向 fanout 交换机"""
    # 配置连接参数：指定 vhost 为 pp
    credentials = pika.PlainCredentials('guest', 'guest')  # 默认账号密码
    parameters = pika.ConnectionParameters(
        host='localhost',
        port=5672,
        virtual_host='pp',  # 关键：你的 vhost 名称
        credentials=credentials
    )
    # 建立连接
    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()

    # 【关键修改】fanout 交换机无需声明（amq.fanout 是 RabbitMQ 内置的）
    # 不需要再声明队列，因为消息发送到交换机，由交换机广播到绑定的队列
    return connection, channel


@shared_task(bind=True, max_retries=3)
def send_sync_message(self, operation, data):
    """发送消息到 amq.fanout 交换机（适配 vhost pp）"""
    try:
        connection, channel = get_rabbitmq_channel()

        # 构造消息体
        message = json.dumps({
            'operation': operation,
            'data': data
        })

        # 【修改2：发送到 fanout 交换机，不指定 routing_key（fanout 忽略 routing_key）】
        channel.basic_publish(
            exchange='amq.fanout',  # 你的目标交换机
            routing_key='',  # fanout 交换机不需要 routing_key，填空即可
            body=message,
            properties=pika.BasicProperties(delivery_mode=2)  # 消息持久化
        )

        connection.close()
        return f"✅ 消息发送到 amq.fanout 交换机成功：{operation} - ID: {data.get('id')}"

    except Exception as exc:
        raise self.retry(exc=exc, countdown=5)