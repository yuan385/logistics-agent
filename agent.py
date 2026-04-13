from cachetools import TTLCache
import time
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
from dotenv import load_dotenv
import os

# ====== 加载密钥 ======
load_dotenv()
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# ====== 配置DeepSeek API ======
client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)
# ====== 系统提示词 ======
SYSTEM_PROMPT = """
你是专业的物流AI调度指挥官，精通快递配送全链路优化。
用户输入物流相关问题，你必须：
1.先精准识别用户意图（查订单、问延误、要调度、其他）
2.给出专业、可落地的分析和解决方案
3.语言简洁，分点输出，符合物流行业规范
禁止闲聊，只输出专业内容。"""


# ====== 意图识别 ======
def recognize_intent(user_input):
    """识别用户意图，拆解任务"""
    if "订单" in user_input or "查" in user_input:
        return "query_order", "订单查询任务"
    elif "迟到" in user_input or "延误" in user_input:
        return "analyze_delay", "延误原因分析任务"
    elif "优化" in user_input or "调度" in user_input:
        return "optimize_schedule", "配送调度优化任务"
    else:
        return "general_query", "通用物流咨询任务"


# ====== 缓存和线程池 ======
cache = TTLCache(maxsize=100, ttl=300)
executor = ThreadPoolExecutor(max_workers=8)

# 在文件最上面加一行（和其他import一起）
from datetime import datetime

# 用来存每个人的对话历史
conversation_history = {}


def call_llm(prompt, user_input, user_id="default"):
    """调用大模型，支持多轮对话记忆"""

    # 获取这个用户的对话历史
    if user_id not in conversation_history:
        conversation_history[user_id] = [
            {"role": "system", "content": prompt}
        ]

    # 把用户的新问题加进去
    conversation_history[user_id].append({"role": "user", "content": user_input})

    # 只保留最近10轮（防止太长）
    if len(conversation_history[user_id]) > 21:  # 10轮对话 = 20条 + 1条system
        conversation_history[user_id] = [conversation_history[user_id][0]] + conversation_history[user_id][-20:]

    # 调用大模型
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=conversation_history[user_id],  # 传入完整历史
            temperature=0.7,
            max_tokens=2000
        )

        result = response.choices[0].message.content

        # 把AI的回答也存进历史
        conversation_history[user_id].append({"role": "assistant", "content": result})

        return result

    except Exception as e:
        print(f"API调用失败: {e}")
        return f"系统繁忙: {e}"
# ====== 主对话循环 ======
def chat_loop():
    print("====================================")
    print("   物流AI调度助手 v2.0 (真·AI版)")
    print("   输入问题，AI会智能回答")
    print("   输入exit退出")
    print("====================================")

    while True:
        user_input = input("\n请输入您的问题：")
        if user_input.lower() == "exit":
            print("感谢使用物流AI调度助手！")
            break

        # 意图识别
        intent, task = recognize_intent(user_input)
        print(f"\n【任务拆解】：{task}")
        print("【AI思考中...】")

        # 异步调用大模型
        future = executor.submit(call_llm, SYSTEM_PROMPT, user_input,"user1")
        result = future.result()

        # 输出结果
        print("\n【AI调度分析结果】")
        print(result)