import json
from django.http import HttpResponse, JsonResponse
from django.views import View
from jj_def import get_redis, update_human_redis, become_hash, become_64_64_picture
from login_zhuce.models import Users
from banji.signals import update_mq
class get_touxiang(View):
    def post(self, request):
        data = json.loads(request.body)
        uuid = data.get('uuid')
        r = get_redis(2)
        redis_data = r.hget(uuid, 'touxiang')
        if redis_data!= b'None':
            if redis_data != 'None':
                response = HttpResponse(redis_data, content_type='image/jpeg')
                return response
            else:
                image_path = f'D:\Django\pp\moren.jpeg'
                with open(image_path, 'rb') as image_file:
                    response = HttpResponse(image_file.read(), content_type='image/jpeg')
                    return response
        else:
            try:
                user = Users.objects.get(uuid=uuid)
                update_human_redis(uuid)
                if user.touxiang != None:
                    response = HttpResponse(user.touxiang, content_type='image/jpeg')
                    return response
                else:
                    image_path = f'D:\Django\pp\moren.jpeg'
                    with open(image_path, 'rb') as image_file:
                        response = HttpResponse(image_file.read(), content_type='image/jpeg')
                        return response
            except Users.DoesNotExist:
                return JsonResponse({'msg': '请先注册账户', 'static': 400})
class update_basic_information(View):
    def post(self, request):
        print(request.body)
        avatar = request.FILES.get('avatar')
        uuid = request.POST.get('uuid')
        massage = request.POST.get('massage')
        massage_save = json.loads(massage)
        uname = massage_save.get('username')

        jg = update_mq(
            filter_kwargs={'uuid': uuid},
            update_kwargs={'username': uname}
        )

        if avatar != None:
            avatar_content = become_64_64_picture(avatar)
            # avatar_content = avatar.read()
            user = Users.objects.get(uuid=uuid)
            user.touxiang = avatar_content
            user.save()
            update_human_redis(uuid)
        if massage != None:
            user = Users.objects.get(uuid=uuid)
            user.basic_information = massage
            user.save()
            update_human_redis(uuid)
        return JsonResponse({'msg': '请先注册账户', 'static': 400})
class get_basic_information(View):
    def post(self, request):
        data = json.loads(request.body)
        uuid = data.get('uuid')
        r = get_redis(2)
        redis_data = r.hget(uuid, 'basic_information')
        if redis_data:
            return JsonResponse({'data': json.loads(redis_data), 'static': 200})
        else:
            try:
                user = Users.objects.get(uuid=uuid)
                update_human_redis(uuid)
                return JsonResponse({'data': json.loads(user.basic_information), 'static': 200})
            except Users.DoesNotExist:
                return JsonResponse({'msg': '请先注册账户', 'static': 400})
class update_add_information(View):
    def post(self, request):
        massage = request.POST.get('massage')
        uuid = request.POST.get('uuid')
        if massage != None:
            user = Users.objects.get(uuid=uuid)
            user.add_information = massage
            user.save()
            update_human_redis(uuid)
        return JsonResponse({'msg': '修改成功', 'static': 200})
class get_add_information(View):
    def post(self, request):
        data = json.loads(request.body)
        uuid = data.get('uuid')
        r = get_redis(2)
        redis_data = r.hget(uuid, 'add_information')
        if redis_data:
            return JsonResponse({'data': json.loads(redis_data), 'static': 200})
        else:
            try:
                user = Users.objects.get(uuid=uuid)
                update_human_redis(uuid)
                return JsonResponse({'data': json.loads(user.add_information), 'static': 200})
            except Users.DoesNotExist:
                return JsonResponse({'msg': '请先注册账户', 'static': 400})
class update_password(View):
    def post(self, request):
        data = json.loads(request.body)
        uuid = data.get('uuid')
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        old_password = become_hash(old_password)
        new_password = become_hash(new_password)
        r = get_redis(2)
        redis_data = r.hget(uuid, 'password')
        redis_data = redis_data.decode('utf-8')
        if redis_data:
            if redis_data != old_password:
                return JsonResponse({'msg': '原密码错误', 'static': 200})
            elif redis_data == old_password:
                user = Users.objects.get(uuid=uuid)
                user.password = new_password
                user.save()
                update_human_redis(uuid)
                return JsonResponse({'msg': '修改成功', 'static': 200})
        else:
            try:
                user = Users.objects.get(uuid=uuid)
                if old_password != user.password:
                    update_human_redis(uuid)
                    return JsonResponse({'msg': '原密码错误', 'static': 200})
                elif old_password == user.password:
                    user.password = new_password
                    user.save()
                    update_human_redis(uuid)
                    return JsonResponse({'msg': '修改成功', 'static': 200})
            except Users.DoesNotExist:
                return JsonResponse({'msg': '尚未注册', 'static': 200})
