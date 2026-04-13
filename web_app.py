import gradio as gr
from openai import OpenAI

client = OpenAI(
    api_key="sk-21fb32d856b94c08b7eb2f0a8d2ba978",  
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