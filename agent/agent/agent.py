import os
import uuid
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, APIRouter
from langchain_classic.agents import create_openai_tools_agent, AgentExecutor
from pydantic import BaseModel
from typing import List, Optional, Dict
# 替换：导入阿里云百炼的Chat模型
from langchain_community.chat_models import ChatTongyi
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import Tool
from api_def.tongzhi import getclass
from api_def.massage import get_base_massage
from api_def.massage import get_add_massage
from api_def.massage import update_basic_information

user_router = APIRouter(prefix='/agent', tags=['agent相关'])
load_dotenv()
app = FastAPI(
    title="agent",
    description="agent",
    version="1.0.0"
)
# 初始化阿里云百炼模型（通义千问）
llm = ChatTongyi(
    model="qwen-turbo",  # 阿里云百炼的通义千问turbo版本
    temperature=0.1,
    max_tokens=2048,
    streaming=False,
    verbose=True,
)


# 封装工具列表（保留扩展位）
tools = [
    Tool(
        name="Getclass",
        func=getclass,
        description="根据用户的uuid来查询用户的班级信息，输入为用户的uuid返回的是一个列表里面分别是用户加入的班级的信息包括班级名和班级uuid，用户如果不特殊询问班级的uuid只回答班级名即可，但你要记住班级的uuid因为其他服务还要使用"
    ),
    Tool(
        name="Get_base_massage",
        func=get_base_massage,
        description="根据用户的uuid来查询用户的基本信息，包括用户的昵称即网名，用户的真实姓名，用户的所在地址，用户的学校名称，用户的年级，如果某一个信息为空提示这个信息用户没有添加"
    ),
    Tool(
        name="Get_add_massage",
        func=get_add_massage,
        description="根据用户的uuid来查询用户的额外信息包括用户的性别，用户的生日信息，用户的简介，如果某一个信息为空提示这个信息用户没有添加"
    ),
    Tool(
        name="Update_basic_information",
        func= update_basic_information,
        description="""用来更新用户的基本信息
        
        1.必传参数uuid 用户的uuid
        2.可选参数avatar 用户的头像图片
        3.其他参数username（昵称，默认用旧值）、real_name（真实姓名，默认用旧值）、address（地址，默认用旧值）、school（学校，默认用旧值）、grade（年级，默认用旧值）
        4.调用逻辑 需要先通过"Get_base_massage"这个工具来获得到旧数据，然后将用户传进来的新的值来替换旧值参数
        举例：用户说把我的学校改为红旗小学，你需要先调用"Get_base_massage"获取其他信息，然后把红旗小学替换旧的学校数据作为参数然后将所有参数包括旧信息传进函数。
        """

    )

]

agent_prompt = ChatPromptTemplate.from_messages([
    ( """你是智能助手，能够调用工具完成用户请求。
    你是智能助手，能够调用工具完成用户请求。
    当用户询问班级的问题是或者你需要用户班级的信息来访问其他工具时你可以用”Getclass“来查询
    最终回答用自然语言，不要返回原始JSON。如果需要请自行解读，
        重要信息：当前对话的用户唯一标识是 {user_uuid}，请将此UUID作为调用需要用户uuid的工具的必传参数。而且不要把user_uuid和其他id混淆
        用“Get_base_massage”来查询用户的基本信息，包括用户的昵称即网名，用户的真实姓名，用户的所在地址，用户的学校名称，用户的年级
        用“Get_add_massage”来查询用户的额外信息包括用户的性别，用户的生日信息，用户的简介，如果某一个信息为空提示这个信息用户没有添加
        用“Update_basic_information”来更改用户的基本信息，包括用户的昵称即网名，用户的真实姓名，用户的所在地址，用户的学校名称，用户的年级。
        """
),
    MessagesPlaceholder(variable_name="chat_history"),
    ("user", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

# 保持不变：创建OpenAI Tools Agent（百炼模型兼容OpenAI格式）
agent = create_openai_tools_agent(llm, tools, agent_prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=5
)

chat_store: Dict[str, Dict] = {
    # session_id: {
    #     "user_uuid": str,
    #     "chat_history": List[Message]
    # }
}

class ChatRequest(BaseModel):
    user_input: str
    user_uuid: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    session_id: str
    user_uuid: str
    reply: str
    success: bool
    error: Optional[str] = None  #

@user_router.post("/chat", response_model=ChatResponse, summary="核心会话接口（支持工具调用）")
async def chat(request: ChatRequest):
    try:
        session_id = request.session_id or str(uuid.uuid4())
        if session_id not in chat_store:
            chat_store[session_id] = {
                "user_uuid": request.user_uuid,
                "chat_history": []
            }
        else:
            if chat_store[session_id]["user_uuid"] != request.user_uuid:
                raise HTTPException(
                    status_code=400,
                    detail=f"session_id {session_id} 不属于用户 {request.user_uuid}"
                )

        chat_history = chat_store[session_id]["chat_history"]

        result = agent_executor.invoke({
            "input": request.user_input,
            "chat_history": chat_history,
            "user_uuid": request.user_uuid
        })



        chat_history.append(HumanMessage(content=request.user_input))
        chat_history.append(AIMessage(content=result["output"]))
        chat_store[session_id]["chat_history"] = chat_history[-20:]

        return ChatResponse(
            session_id=session_id,
            user_uuid=request.user_uuid,
            reply=result["output"],
            success=True
        )

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"会话处理失败：{str(e)}"
        )

@user_router.delete("/chat/{session_id}", summary="清空会话上下文")
async def clear_chat(session_id: str):
    if session_id in chat_store:
        del chat_store[session_id]
        return {"message": f"会话 {session_id} 已清空", "success": True}
    raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")