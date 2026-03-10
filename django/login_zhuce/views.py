from django.contrib.auth.hashers import check_password
from django.shortcuts import render
# Create your views here.
from django.http import JsonResponse, HttpResponse
from django.core.mail import send_mail
from django.conf import settings
from jj_def import get_redis, become_uuid, become_hash, check_emailiscreate, update_human_redis
from django_redis import get_redis_connection
import random
import string
import json
from django.views import View
import logging
import redis
import uuid
from django.core.exceptions import ObjectDoesNotExist
from .models import Users
def generate_verification_code(length=6):
    """生成一个指定长度的随机验证码"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
class get_yanzhengma(View):
    def post(self, request):
        data = json.loads(request.body)
        email = data.get('email')
        if not email:
            return JsonResponse({'error': 'Email is required'}, status=400)

        verification_code = generate_verification_code()
        try:
            # 尝试发送验证码邮件
            send_mail("砰砰验证码", message=f"您的验证码为:{verification_code}", recipient_list=[email], from_email=None)
        except Exception as e:
            logging.error(f"Failed to send verification code email to {email}: {e}")
            return JsonResponse({'error': 'Failed to send verification code'}, status=500)

        try:
            # 尝试在 Redis 中存储验证码
            redis = get_redis_connection()
            redis.setex(email, 300, verification_code)
        except Exception as e:
            # 记录存储验证码到 Redis 时遇到的错误
            logging.error(f"Failed to store verification code in Redis for {email}: {e}")
            # 可能需要清理已发送的邮件，或者至少通知用户他们的验证码可能未被正确存储
            # 但在这个例子中，我们仅返回错误响应
            return JsonResponse({'error': 'Failed to store verification code'}, status=500)

        # 如果一切顺利，返回成功响应
        return JsonResponse({'success': 'Verification code sent to your email'})
class Zhuce(View):
    def post(self, request):
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        yzm = data.get('yzm')
        r1 = get_redis(1)
        r2 = get_redis(2)
        value = r1.get(email)
        if value is not None:
            value = value.decode('utf-8')
        if value is None:
            return JsonResponse({'error': '请先获取验证码，或验证码已过期','status':400})
        elif yzm != value:
            return JsonResponse({'error': '验证码错误','status':400})
        else:
            k = check_emailiscreate(email)
            if k == False:
                return JsonResponse({'error': '账户已经存在','status':400})
            if k == True:
                uuid = become_uuid(email)
                password = become_hash(password)
                basic_information = {
                    'username': '匿名的带头大哥',
                    'real_name': '',
                    'address': '',
                    'school': '',
                    'grade': ''
                }
                add_information = {
                    'gebder':'',
                    'birthday':'',
                    'gerenjianjie':''
                }
                class_information = []
                basic_information = json.dumps(basic_information)
                add_information = json.dumps(add_information)
                user = Users(
                    uuid=uuid,
                    email=email,
                    password=password,
                    basic_information=basic_information,
                    add_information=add_information,
                    class_information = class_information
                )
                data2 = {
                    'uuid': uuid,
                    'password': password,
                }
                data2 = json.dumps(data2)
                user.save()
                r2.set(email,data2)
                update_human_redis(uuid)
                return JsonResponse({'uuid': uuid,'static':200}, status=200)
class check_uuid(View):
    def post(self, request):
        data = json.loads(request.body)
        uuid = data.get('uuid')
        r = get_redis(2)
        redis_data = r.exists(uuid)
        if redis_data:
            return JsonResponse({'msg': 'True', 'static': 200})
        else:
            try:
                update_human_redis(uuid)
                return JsonResponse({'msg': 'True', 'static': 200})
            except Users.DoesNotExist:
                return JsonResponse({'msg': 'False', 'static': 400})
class login(View):
    def post(self, request):
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        password = become_hash(password)
        r = get_redis(2)
        redis_data = r.get(email)
        if redis_data:
            value_str = redis_data.decode('utf-8')
            value_dict = json.loads(value_str)
            if password == value_dict['password']:
                return JsonResponse({'msg': '登陆成功', 'static': 200,'uuid': value_dict['uuid']})
            else:
                return JsonResponse({'msg': '密码错误', 'static': 400})
        else:
            try:
                user = Users.objects.get(email = email)
                data2 = {
                    'uuid': str(user.uuid),
                    'password': user.password,
                }
                data2 = json.dumps(data2)
                r.set(email, data2)
                if password == user.password:
                    return JsonResponse({'msg': '登录成功', 'static': 200 ,'uuid': user.uuid})
                else:
                    return JsonResponse({'msg': '密码错误1', 'static': 400})
            except Users.DoesNotExist:
                return JsonResponse({'msg': '请先注册账户', 'static': 400})
