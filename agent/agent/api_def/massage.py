import requests
import json

def get_base_massage(uuid: str):
    api = "http://localhost:8000/massage/get_basic_information/"

    try:
        response = requests.post(
            api,
            json={"uuid": uuid},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        print(data)
        return data
    except Exception as e:
        print(e)

def get_add_massage(uuid: str):
    api = "http://localhost:8000/massage/get_add_information/"

    try:
        response = requests.post(
            api,
            json={"uuid": uuid},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        print(data)
        return data
    except Exception as e:
        print(e)


def update_basic_information(uuid,avatar=None, username = None, real_name = None, address = None, school = None, grade = None):
    api = "http://localhost:8000/massage/update_basic_information/"
    # 保留你原本的massage字典构建逻辑（仅修复键名的字符串格式问题）
    massage = {
        "username": username,  # 注意：键名需要是字符串，你原来的写法会把变量值当键名，这是隐藏问题
        "real_name": real_name,
        "address": address,
        "school": school,
        "grade": grade
    }
    massage = json.dumps(massage)
    print(json.loads(massage))
    # 核心修复：构建multipart/form-data格式（支持文件+文本）
    # 1. 文本参数放在data里
    data = {
        "uuid": uuid,
        "massage": massage
    }
    # 2. 文件参数放在files里（仅当avatar不为空时传递）
    files = None
    if avatar is not None:
        # 兼容文件路径/文件对象两种传入方式
        if isinstance(avatar, str):  # 如果传入的是文件路径
            files = {"avatar": open(avatar, "rb")}
        else:  # 如果传入的是文件对象（如UploadFile/FileIO）
            files = {"avatar": avatar}

    # 发送请求（替换json参数为data+files）
    response = requests.post(
        api,
        data=data,  # 文本参数
        files=files,  # 文件参数（头像）
        timeout=10
    )
    response.raise_for_status()
    data = response.json()

    # 关闭文件句柄（如果是通过路径打开的文件）
    if files and isinstance(avatar, str):
        files["avatar"].close()

    return data
