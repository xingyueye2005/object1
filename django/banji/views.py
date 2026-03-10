import base64
import json
from pydoc import classname
from random import random

from django.http import JsonResponse
from django.views import View

from jj_def import update_class_redis, update_human_redis, make_send_class_information, become_64_64_picture, get_redis, \
    make_human_dict,Save_uuid_class
from login_zhuce.models import Users
from .models import Class_massages
from uuid import uuid4


# Create your views here.
class create_class(View):
    def post(self, request):
        avatar = request.FILES.get('avatar')
        if avatar == None:
            return JsonResponse({'msg': '请上传班级头像', 'static': 400})
        avatar = become_64_64_picture(avatar)
        uuid = request.POST.get('uuid')
        create_password = request.POST.get('create_password')
        if create_password != '888888':
            return JsonResponse({'msg': '密码错误', 'static': 400})
        class_uuid = uuid4()
        user = Users.objects.get(uuid=uuid)
        class_information = user.class_information
        class_information.append(str(class_uuid))
        username_information = user.basic_information
        username_information = json.loads(username_information)
        username = username_information.get('username')
        user.save()
        update_human_redis(uuid)
        class_name = request.POST.get('class_name')
        data = {uuid: 'owner'}
        data = json.dumps(data, indent=4)
        class_massage = Class_massages(
            class_uuid=class_uuid,
            class_name=class_name,
            picture=avatar,
            persons=data,
            gonggao='无'
        )
        class_massage.save()
        Save_uuid_class(uuid, class_uuid, 'owner',username,class_name)
        update_class_redis(class_uuid)
        return JsonResponse({'msg': '建立完毕', 'static': 200})


class join_class(View):
    def post(self, request):
        uuid = request.POST.get('uuid')
        uuid = str(uuid)
        yaoqingma = request.POST.get('yaoqingma')
        yaoqingma = str(yaoqingma)
        try:
            class_massage = Class_massages.objects.get(class_uuid=yaoqingma)
            user = Users.objects.get(uuid=uuid)
            class_information = user.class_information
            if yaoqingma in class_information:
                return JsonResponse({'msg': '你已经在此班级中', 'static': 200})
            persons = json.loads(class_massage.persons)
            persons[uuid] = 'student'
            class_massage.persons = json.dumps(persons)
            class_information.append(str(yaoqingma))
            class_name = class_massage.class_name
            class_massage.save()
            user.save()
            update_human_redis(uuid)
            update_class_redis(yaoqingma)
            username_information = user.basic_information
            username_information = json.loads(username_information)
            username = username_information.get('username')
            Save_uuid_class(uuid, yaoqingma, 'student',username,class_name)
            return JsonResponse({'msg': '加入成功', 'static': 200})
        except Exception as e:
            print(e)
            return JsonResponse({'msg': '没有找到匹配的班级', 'static': 200})


class send_class_information(View):
    def post(self, request):
        uuid = request.POST.get('uuid')
        user = Users.objects.get(uuid=uuid)
        class_information = user.class_information
        data = make_send_class_information(class_information, uuid)
        return JsonResponse({'msg': data, 'static': 200})


class send_human_information(View):
    def post(self, request):
        class_uuid = request.POST.get('class_uuid')
        send_human_list = []
        r3 = get_redis(3)
        persons = r3.hget(str(class_uuid), 'persons')
        if persons:
            class_name = r3.hget(str(class_uuid), 'class_name')
            class_name = class_name.decode('utf-8')
            class_gonggao = r3.hget(str(class_uuid), 'gonggao')
            class_gonggao = class_gonggao.decode('utf-8') if isinstance(class_gonggao, bytes) else (class_gonggao or '')
            persons = json.loads(persons)
            for uuid, identity in persons.items():
                human_list = make_human_dict(uuid)
                if human_list != {}:
                    human_list['uuid'] = uuid
                    human_list['identity'] = identity
                    send_human_list.append(human_list)
            return JsonResponse({'msg': send_human_list, 'class_name': class_name, 'class_gonggao':class_gonggao,'static': 200})
        else:
            try:
                class_information = Class_massages.objects.get(class_uuid=class_uuid)
                persons = json.loads(class_information.persons)
                class_name = class_information.class_name
                class_gonggao = class_information.gonggao
                for uuid, identity in persons.items():
                    human_list = make_human_dict(uuid)
                    if human_list != {}:
                        human_list[uuid] = uuid
                        human_list[identity] = identity
                        send_human_list.append(human_list)
                update_class_redis(class_uuid)
                return JsonResponse({'msg': send_human_list, 'class_name': class_name,'class_gonggao':class_gonggao, 'static': 200})
            except Class_massages.DoesNotExist:
                return JsonResponse({'error': '没找到班级', 'static': 400})
class make_card(View):
    def post(self, request):
        uuid = request.POST.get('uuid')
        send_dict = {}
        r2 = get_redis(2)
        basic_information = r2.hget(str(uuid), 'basic_information')
        if basic_information:
            add_information = r2.hget(str(uuid), 'add_information')
            touxiang = r2.hget(str(uuid), 'touxiang')
            basic_information = json.loads(basic_information)
            add_information = json.loads(add_information)
            send_dict['add_information'] = add_information
            send_dict['basic_information'] = basic_information
            touxiang = str(base64.b64encode(touxiang).decode('utf-8'))
            send_dict['touxiang'] = touxiang
            return JsonResponse({'msg': send_dict, 'static': 200})
        else:
            try:
                user = Users.objects.get(uuid=uuid)
                touxiang = str(base64.b64encode(user.touxiang).decode('utf-8'))
                basic_information = user.basic_information
                add_information = user.add_information
                basic_information = json.loads(basic_information)
                add_information = json.loads(add_information)
                send_dict['add_information'] = add_information
                send_dict['touxiang'] = touxiang
                send_dict['basic_information'] = basic_information
                update_human_redis(uuid)
                return JsonResponse({'msg': send_dict, 'static': 200})
            except Users.DoesNotExist:
                return JsonResponse({'error':'未找到uuid','static': 400})
class update_new_human_massage(View):
    def post(self, request):
        update_dict = {}
        data = json.loads(request.body)
        new_dict = data['class_dict']
        class_uuid = data['class_uuid']
        for i in new_dict:
            key = i['uuid']
            value = i['identity']
            update_dict[key] = value
        try:
            class_information = Class_massages.objects.get(class_uuid=class_uuid)
            class_information.persons = json.dumps(update_dict)
            class_information.save()
            update_class_redis(class_uuid)
            return JsonResponse({'msg': '修改成功', 'static': 200})
        except Class_massages.DoesNotExist:
            return JsonResponse({'msg': '没找到班级', 'static': 400})

class Update_announcement(View):
    def post(self, request):
        dict = json.loads(request.body)
        print(dict)
        uuid = dict['class_uuid']
        gonggao = dict['announcement']
        class_information = Class_massages.objects.get(class_uuid=uuid)
        class_information.gonggao = gonggao
        class_information.save()
        r3 = get_redis(3)
        jg = r3.delete(uuid)
        print(jg)
        return JsonResponse({'msg': '修改成功', 'static': 200})
def az (request):
    if request.method == 'GET':  # 支持GET请求（Android端直接请求）
        # 生成10个随机数据点（x从0递增，y为20.0-35.0的温度值，保留2位小数）
        data_points = []
        for x in range(10):
            y = round(random.uniform(20.0, 35.0), 2)  # 随机温度
            data_points.append({"x": x, "y": y})

        # 构造响应数据（与Android端解析逻辑匹配）
        response = {
            "status": "success",
            "data": data_points
        }
        return JsonResponse(response, status=200)

        # 非GET请求返回错误
    return JsonResponse(
        {"status": "error", "message": "仅支持GET请求"},
        status=405
    )