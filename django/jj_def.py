import hashlib
import io
import json
import os
import uuid
import base64
from PIL import Image
import cv2
import numpy as np
import redis
from login_zhuce.models import Users
from banji.models import Class_massages,Uuid_class

def get_redis(db_index):
    return redis.StrictRedis(
        host='127.0.0.1',
        port=6379,
        db=db_index,
        password='jiangxingyu2005'
    )

def become_uuid(email):
    email_bytes = email.encode('utf-8')
    hashed = hashlib.sha256(email_bytes).digest()
    uuid_obj = uuid.UUID(bytes=hashed[:16])
    uuid_str = str(uuid_obj)
    return uuid_str


def become_hash(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()
def check_emailiscreate(email):
    r = get_redis(2)
    redis_data = r.get(email)
    if redis_data:
        return False
    else:
        try:
            user = Users.objects.get(email=email)
            data = {
                'uuid':user.uuid,
                'password':user.password
            }
            data = json.dumps(data)
            r.set(user.email,data)
            return False
        except Users.DoesNotExist:
            return True
def update_human_redis(uuid):
    user = Users.objects.get(uuid=uuid)
    r2 = get_redis(2)
    if user.touxiang == None:
        touxiang = 'None'
    else:
        touxiang = user.touxiang
    data = {
        'email': user.email,
        'password': user.password,
        'touxiang': touxiang,
        'basic_information':user.basic_information,
        'add_information':user.add_information,
        'class_information':json.dumps(user.class_information),
    }
    # data['touxiang'] = data['touxiang'].decode('utf-8')
    r2.hset(str(uuid),mapping=data)
def update_class_redis(class_uuid):
    class_massages = Class_massages.objects.get(class_uuid=class_uuid)
    r3 = get_redis(3)
    data = {
        'picture':class_massages.picture,
        'class_name':class_massages.class_name,
        'persons':class_massages.persons,
        'gonggao':class_massages.gonggao,
    }
    r3.hset(str(class_uuid),mapping=data)
def make_send_class_information(list,uuid):
    send_class_information = []
    update_class_information = []
    for i in list:
        r3 = get_redis(3)
        class_name = r3.hget(str(i), 'class_name')
        if class_name:
            class_name = class_name.decode('utf-8')
            class_picture = r3.hget(str(i), 'picture')
            data = {'class_name':class_name,'class_picture':str(base64.b64encode(class_picture).decode('utf-8')),'class_uuid': i}
            send_class_information.append(data)
            update_class_information.append(i)
        else:
            try:
                class_massage = Class_massages.objects.get(class_uuid=i)
                class_name = class_massage.class_name
                class_picture = class_massage.picture
                data = {'class_name':class_name,'class_picture':str(base64.b64encode(class_picture).decode('utf-8')),'class_uuid': i}
                update_class_redis(str(i))
                send_class_information.append(data)
                update_class_information.append(i)
            except Class_massages.DoesNotExist:
                pass
    user = Users.objects.get(uuid=uuid)
    user.class_information = update_class_information
    user.save()
    update_human_redis(uuid)
    return send_class_information
def make_human_dict(uuid):
    human_dict = {}
    r2 = get_redis(2)
    basic_information = r2.hget(str(uuid), 'basic_information')
    if basic_information:
        basic_information = json.loads(basic_information)
        touxiang = r2.hget(str(uuid), 'touxiang')
        human_dict['touxiang'] = str(base64.b64encode(touxiang).decode('utf-8'))
        human_dict['human_name'] = basic_information['username']
        return human_dict
    else:
        try:
            user = Users.objects.get(uuid=uuid)
            basic_information = user.basic_information
            basic_information = json.loads(basic_information)
            touxiang = user.touxiang
            human_dict['touxiang'] = str(base64.b64encode(touxiang).decode('utf-8'))
            human_dict['human_name'] = basic_information['username']
            update_human_redis(uuid)
            return human_dict
        except Users.DoesNotExist:
            return {}
def become_64_64_picture(avatar):

    # 将 UploadedFile 对象转换为可读取的文件对象
    avatar_stream = io.BytesIO(avatar.read())
    avatar_stream.seek(0)  # 重置流的位置到开头

    # 使用 OpenCV 从字节流中读取图片（注意：这里可能需要先转换为PIL Image再转换为OpenCV格式）
    # 由于直接读取可能不兼容，我们先用PIL读取，再转换为OpenCV格式
    pil_image = Image.open(avatar_stream)
    opencv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

    # 调整图片大小到64x64
    height, width = opencv_image.shape[:2]

    # 计算缩小比例
    if width < height:
        scale_percent = 128 / width
    else:
        scale_percent = 128 / height

    # 计算新的宽度和高度
    new_width = int(width * scale_percent)
    new_height = int(height * scale_percent)

    # 缩放图像
    resized_image = cv2.resize(opencv_image, (new_width, new_height))

    # 将调整大小后的图片转换回二进制数据（使用JPEG编码）
    _, buffer = cv2.imencode('.jpg', resized_image)
    binary_data = buffer.tobytes()
    return binary_data
    # 现在 binary_data 包含了64x64大小的图片的二进制数据

def Save_uuid_class(user_uuid,class_uuid,quanxian,username,classname):
    print(user_uuid,class_uuid,quanxian,username)
    user = Users.objects.get(uuid=user_uuid)
    cls = Class_massages.objects.get(class_uuid=class_uuid)
    Uuid_class.objects.create(uuid=user,class_uuid=cls,quanxian=quanxian,username=username,classname=classname)

