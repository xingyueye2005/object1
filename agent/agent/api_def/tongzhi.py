import requests
import json

def getclass(uuid: str):
    api = "http://localhost:8001/tongzhi/get_class_information"

    try:
        response = requests.post(
            api,
            json={"user_uuid": uuid},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        jg = []
        for item in data['data']:
            # 提取班级名称和UUID（做空值保护，避免KeyError）
            class_name = item.get('name', '未知班级')
            class_uuid = item.get('id', '未知UUID')
            # 拼接成指定格式的字符串
            str_item = f"加入了班级名为{class_name}的班级，这个班级的uuid是{class_uuid}"
            # 添加到结果列表
            jg.append(str_item)
        return jg
    except Exception as e:
        print(e)