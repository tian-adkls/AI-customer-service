# 多Agent协同运营自动化系统 MVP
# 运行方式：
# 1. pip install fastapi uvicorn pydantic
# 2. python multi_agent_customer_service_mvp.py
# 3. 浏览器打开：http://127.0.0.1:8000/docs

from fastapi import FastAPI
from pydantic import BaseModel
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import uvicorn

app = FastAPI(title="Multi-Agent Customer Service MVP")
executor = ThreadPoolExecutor(max_workers=5)


# =========================
# 模拟知识库
# =========================
knowledge_base = {
    "订单状态": "您的订单正在配送中，预计2天内送达。",
    "退款": "退款申请已提交，预计3-5个工作日到账。",
    "发票": "电子发票将在支付完成后自动发送到您的邮箱。",
    "优惠券": "优惠券可在结算页面自动使用。",
}


# =========================
# 请求模型
# =========================
class UserRequest(BaseModel):
    user_id: str
    message: str


class FeedbackRequest(BaseModel):
    user_id: str
    message: str
    satisfied: bool


# =========================
# Agent 1：情绪分析 Agent
# =========================
def sentiment_agent(text: str):
    negative_words = ["生气", "投诉", "差", "慢", "垃圾", "退款", "不满意"]
    positive_words = ["谢谢", "满意", "很好", "喜欢", "不错"]

    for word in negative_words:
        if word in text:
            return "negative"

    for word in positive_words:
        if word in text:
            return "positive"

    return "neutral"


# =========================
# Agent 2：问题分类 Agent
# =========================
def classify_agent(text: str):
    for key in knowledge_base.keys():
        if key in text:
            return key
    return "人工客服"


# =========================
# Agent 3：知识库回答 Agent
# =========================
def answer_agent(category: str):
    if category in knowledge_base:
        return knowledge_base[category]
    return "您的问题较复杂，已为您转接人工客服。"


# =========================
# Agent 4：补偿策略 Agent
# =========================
def compensation_agent(sentiment: str):
    if sentiment == "negative":
        return "系统建议：赠送5元无门槛优惠券进行安抚。"
    return "无需额外补偿。"


# =========================
# 多Agent协调器
# =========================
def multi_agent_orchestrator(user_message: str):
    future_sentiment = executor.submit(sentiment_agent, user_message)
    future_category = executor.submit(classify_agent, user_message)

    sentiment = future_sentiment.result()
    category = future_category.result()

    future_answer = executor.submit(answer_agent, category)
    future_compensation = executor.submit(compensation_agent, sentiment)

    answer = future_answer.result()
    compensation = future_compensation.result()

    return {
        "sentiment": sentiment,
        "category": category,
        "answer": answer,
        "compensation": compensation,
        "timestamp": str(datetime.now())
    }


# =========================
# 内存反馈数据库（MVP版本）
# =========================
feedback_db = []


# =========================
# API：客服对话入口
# =========================
@app.post("/chat")
def chat(req: UserRequest):
    result = multi_agent_orchestrator(req.message)

    return {
        "user_id": req.user_id,
        "message": req.message,
        "result": result
    }


# =========================
# API：反馈闭环
# =========================
@app.post("/feedback")
def feedback(req: FeedbackRequest):
    item = {
        "user_id": req.user_id,
        "message": req.message,
        "satisfied": req.satisfied,
        "time": str(datetime.now())
    }

    feedback_db.append(item)

    if not req.satisfied:
        next_action = "自动升级为人工客服优先处理"
    else:
        next_action = "本次服务闭环完成"

    return {
        "status": "success",
        "next_action": next_action,
        "record": item
    }


# =========================
# API：查看反馈数据
# =========================
@app.get("/feedback/list")
def feedback_list():
    return {
        "total": len(feedback_db),
        "data": feedback_db
    }


# =========================
# 启动服务
# =========================
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
