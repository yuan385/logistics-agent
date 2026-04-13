import os
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    print("⚠️ 警告：没有找到API密钥，请检查.env文件")

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)
SYSTEM_PROMPT = """
你是专业的物流AI调度指挥官，精通快递配送全链路优化。
用户输入物流相关问题，你必须给出专业、可落地的分析和解决方案。
语言简洁，分点输出。
"""

def chat_with_ai(message, history):
    """和AI对话"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"出错了：{e}"

# 创建网页界面
gr.ChatInterface(
    fn=chat_with_ai,
    title="物流AI调度助手",
    description="问我任何物流问题：查订单、问延误、优化路线..."
).launch()
