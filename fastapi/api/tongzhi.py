import json
from os import times

import arrow
from typing import Dict, List
from django.db.models.expressions import result
from fastapi import APIRouter, Body, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from sql_orm.massage import Massage

user_router = APIRouter(prefix='/tongzhi', tags=['通知相关'])
from sql_orm.user_class import AsyncSessionLocal,User_class
from jj_api import get_redis_client

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

async def send_class(user_uuid)->List[Dict]:
    try:
        rs = await get_redis_client(4)
        jg = await rs.get(user_uuid)
        if jg is None:
            async for db in get_db():
                query = select(User_class.class_uuid, User_class.classname).where(User_class.uuid == user_uuid)
                result = await db.execute(query)
                rows = result.fetchall()
                jg = [{"id": row[0], "name": row[1]} for row in rows]
                str = json.dumps(jg)
                await rs.set(user_uuid, str)
                return jg
        else:
            jg = json.loads(jg)
            return jg
    except Exception as e:
        print(e)

@user_router.post('/get_class_information')
async def get_class_information(data: dict = Body(...)):
    user_uuid = data['user_uuid']
    jg = await send_class(user_uuid)
    return {
        "code": 200,
        "data": jg
    }

@user_router.post('/get_information')
async def get_information(data: dict = Body(...)):
    user_uuid = data['useruuid']
    classuuids = data['classIds']
    content = data['content']
    title = data['title']
    async for db in get_db():
        result = await db.execute(select(User_class.username,User_class.classname).where(User_class.uuid == user_uuid))
        user_class_data = result.first()
        username = user_class_data.username
        classname = user_class_data.classname
        current_time = datetime.now().strftime("%Y年%m月%d日 %H时%M分%S秒")

        for i in classuuids:
            sj = Massage(
                user_uuid = user_uuid,
                class_uuid = i,
                content = content,
                title = title,
                username = username,
                classname = classname,
                time = current_time,
            )
            db.add(sj)
            await db.commit()
    return {
        "code": 200,
    }
@user_router.post('/send_information')
async def send_information(data: dict = Body(...)):
    user_uuid = data['user_uuid']
    classes = await send_class(user_uuid)
    classid_list = [item["id"] for item in classes]
    async for db in get_db():
        stmt = select(
            Massage.id,
            Massage.username,
            Massage.classname,
            Massage.content,
            Massage.title,
            Massage.time
        ).where(Massage.class_uuid.in_(classid_list))
        result = await db.execute(stmt)
        # 获取所有结果行
        rows = result.all()
        jg =  [
        {
            "id": row.id,
            "username": row.username,
            "classname": row.classname,
            "content": row.content,
            "title": row.title,
            "time": row.time
        }
        for row in rows
    ]
    return {
        "code": 200,
        "data": jg
    }
@user_router.post("/get_notification_detail")
async def get_notification_detail(data: dict = Body(...)):
    async for db in get_db():
        id = data["notification_id"]
        stmt = select(Massage).where(
            Massage.id == id,
        )
        result = await db.execute(stmt)
        notification = result.scalar_one_or_none()

        if not notification:
            return {"code": 404, "msg": "通知不存在", "data": None}

        return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": notification.id,
            "title": notification.title,
            "username": notification.username,
            "classname": notification.classname,
            "content": notification.content,
            "time": notification.time
        }
    }



