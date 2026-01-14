import requests
import json

# -------------------------- 基础配置（Basic Configuration）--------------------------
API_KEY = "df9b430b0f8146ce9ef47e089ec77a06.4xsi3uw4ZD09Rzec"  # 你的智谱API Key（Your Zhipu API Key）
MODEL_NAME = "glm-4"     # 模型名称（Model name）
API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"  # 固定接口地址（Fixed API URL）
MAX_DIALOG_ROUNDS = 10  # 最大对话轮数（避免token超限）（Max dialog rounds to avoid token limit）

# 初始化对话历史（Initialize dialog history）- 全局变量（global variable）
dialog_history = []

# -------------------------- 上下文对话核心函数（Core Function for Contextual Dialogue）--------------------------
def chat_with_context(user_input):
    """
    带上下文的API调用（API call with context）
    :param user_input: 当前用户输入（Current user input）
    :return: 模型回答（Model answer）/ None（调用失败）
    """
    # 关键修复：声明使用全局的dialog_history（Key Fix: declare to use global dialog_history）
    global dialog_history  

    # 1. 将当前用户输入添加到对话历史（Add current user input to dialog history）
    dialog_history.append({"role": "user", "content": user_input})

    # 2. 限制对话历史长度（Limit dialog history length）- 只保留最近MAX_DIALOG_ROUNDS轮
    if len(dialog_history) > MAX_DIALOG_ROUNDS * 2:  # 每轮包含user+assistant，故×2
        dialog_history = dialog_history[-MAX_DIALOG_ROUNDS*2:]  # 截取最后N轮

    # 3. 构造请求头（Construct request headers）
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }

    # 4. 构造请求体（包含完整对话历史）（Construct request body with full dialog history）
    request_data = {
        "model": MODEL_NAME,
        "messages": dialog_history,  # 传入完整对话历史，实现上下文能力
        "temperature": 0.7,
        "max_tokens": 1024
    }

    try:
        # 5. 发送请求（Send request）
        response = requests.post(
            url=API_URL,
            headers=headers,
            data=json.dumps(request_data),
            timeout=30
        )
        response.raise_for_status()
        result = response.json()

        # 6. 提取模型回答（Extract model answer）
        if "choices" in result and len(result["choices"]) > 0:
            assistant_answer = result["choices"][0]["message"]["content"]
            # 7. 将模型回答添加到对话历史（Add model answer to dialog history）
            dialog_history.append({"role": "assistant", "content": assistant_answer})
            return assistant_answer
        else:
            print("无有效回答（No valid answer）")
            return None

    except Exception as e:
        print(f"API调用失败（API call failed）：{e}")
        return None

# -------------------------- 交互式对话主循环（Interactive Dialogue Main Loop）--------------------------
if __name__ == "__main__":
    print("===== 智谱大模型上下文对话（Zhipu LLM Contextual Dialogue） =====")
    print("输入「退出」或「quit」结束对话（Enter '退出' or 'quit' to end dialogue）\n")

    while True:
        # 获取用户输入（Get user input）
        user_input = input("你（You）：")
        
        # 退出条件（Quit condition）
        if user_input.strip().lower() in ["退出", "quit", "exit"]:
            print("模型（Model）：对话结束，再见！（Dialogue ended, bye!）")
            break
        
        # 空输入处理（Empty input handling）
        if not user_input.strip():
            print("模型（Model）：请输入有效内容！（Please enter valid content!）")
            continue
        
        # 调用API并获取回答（Call API and get answer）
        answer = chat_with_context(user_input)
        if answer:
            print(f"模型（Model）：{answer}\n")