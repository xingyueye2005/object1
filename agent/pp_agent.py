import os
import requests
from dotenv import load_dotenv
from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import Tool
from langchain_community.chat_models import QianfanChatEndpoint
from langchain_core.messages import HumanMessage



# 加载模型
llm = QianfanChatEndpoint(
    model="qwen-turbo",
    temperature=0.1,
    max_tokens=2048
)



