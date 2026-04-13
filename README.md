# 物流AI调度助手

## 功能
- 意图识别（查订单/问延误/要调度）
- 多轮对话记忆
- 高并发优化（线程池+缓存）

## 运行方法
1. pip install -r requirements.txt
2. 创建 .env 文件，填入 DEEPSEEK_API_KEY=你的密钥
3. python main.py

## 技术栈
- Python
- DeepSeek API
- cachetools