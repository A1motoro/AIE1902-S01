import requests
import json
import argparse
# -------------------------- Key Configuration (Replace with your information) --------------------------
api = "df9b430b0f8146ce9ef47e089ec77a06.4xsi3uw4ZD09Rzec"  # Your Zhipu API Key, keep it confidential
MODEL = "glm-4"     # Model name: Zhipu commonly used models - glm-4 (latest version), glm-3-turbo (lightweight version)
# ------------------------------------------------------------------------------


# -------------------------- 终端参数解析 --------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Single Round Generation Task - API Batch Calling (All with Reference)")
    parser.add_argument("--prompt_json_path", type=str, default="./SingleRound_test.json", help="JSON路径（全局Few-Shot+待处理列表）")
    parser.add_argument("--temperature", type=float, default=0.8, help="生成随机性（0~1，推荐0.7-0.9）")
    parser.add_argument("--max_tokens", type=int, default=200, help="生成最大长度（疏导话术建议200以内）")
    parser.add_argument("--response_save_path", type=str, default="./SingleRound_results.json", help="响应保存路径")
    return parser.parse_args()

# -------------------------- 拼接Few-Shot Prompt --------------------------
def build_core_prompt(global_fewshot, input_text):
    """拼接生成式任务的核心Prompt"""
    try:
        examples_str = ""
        for idx, example in enumerate(global_fewshot["examples"], start=1):
            examples_str += f"示例{idx}：\n输入：{example['input_text']}\n疏导话术：{example['response']}\n"
        
        core_prompt = (
            f"{global_fewshot['task_description']}\n\n"
            f"参考示例：\n{examples_str}\n"
            f"请处理以下内容：{input_text}"
        )
        return core_prompt
    except KeyError as e:
        print(f"Prompt拼接失败：缺失字段 {e}")
        return None

# -------------------------- 单次API调用 --------------------------
def zhipu_api_single_call(api_key, model_name, core_prompt, temperature, max_tokens):
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    data = {
        "model": model_name,
        "messages": [{"role": "user", "content": core_prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    try:
        response = requests.post(url=url, headers=headers, data=json.dumps(data), timeout=30)
        response.raise_for_status()
        result = response.json()
        if "choices" not in result or len(result["choices"]) == 0:
            return None, "未获取到模型回复"
        return result["choices"][0]["message"]["content"], result
    except Exception as e:
        return None, f"调用失败：{str(e)}"

# -------------------------- 批量调用主逻辑 --------------------------
def batch_generation():
    args = parse_args()
    # 替换为自己的智谱API Key
    API_KEY = api
    MODEL_NAME = MODEL

    # 1. 读取JSON配置（所有样本均含true_response）
    try:
        with open(args.prompt_json_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        global_fewshot = config["global_fewshot"]
        to_process_list = config["to_process_list"]
        print(f"✅ 加载成功：{len(to_process_list)}条待生成样本（全部含参考话术）")
    except Exception as e:
        print(f"❌ 读取JSON失败：{e}")
        return

    # 2. 批量生成
    batch_response = []
    for idx, item in enumerate(to_process_list, start=1):
        input_text = item["input_text"]
        true_response = item["true_response"]  # 确保读取所有样本的参考话术
        print(f"\n处理第{idx}条：{input_text[:30]}...")

        # 拼接Prompt
        core_prompt = build_core_prompt(global_fewshot, input_text)
        if not core_prompt:
            batch_response.append({
                "prompt_index": idx,
                "input_text": input_text,
                "true_response": true_response,  # 保存参考话术
                "model_answer": None,
                "status": "failed",
                "error": "Prompt拼接失败"
            })
            print("❌ Prompt拼接失败")
            continue

        # 调用API
        model_answer, full_response = zhipu_api_single_call(
            API_KEY, MODEL_NAME, core_prompt, args.temperature, args.max_tokens
        )

        # 记录结果（确保每条都保存true_response）
        batch_response.append({
            "prompt_index": idx,
            "input_text": input_text,
            "true_response": true_response,  # 必存参考话术
            "core_prompt": core_prompt,
            "model_answer": model_answer,
            "full_response": full_response,
            "status": "success" if model_answer else "failed"
        })

        # 打印结果
        if model_answer:
            print(f"✅ 生成结果：{model_answer}")
        else:
            print(f"❌ 调用失败：{full_response}")

    # 3. 保存结果
    try:
        with open(args.response_save_path, "w", encoding="utf-8") as f:
            json.dump(batch_response, f, ensure_ascii=False, indent=4)
        success_num = len([r for r in batch_response if r["status"] == "success"])
        print(f"\n📊 批量生成完成：成功{success_num}/{len(batch_response)}条（全部含参考话术）")
        print(f"💾 结果已保存至：{args.response_save_path}")
    except Exception as e:
        print(f"❌ 保存结果失败：{e}")

if __name__ == "__main__":
    batch_generation()


'''
python SingleRound_test.py --prompt_json_path ./SingleRound_test.json --temperature 0.8 --max_tokens 200 --response_save_path ./SingleRound_results.json
'''