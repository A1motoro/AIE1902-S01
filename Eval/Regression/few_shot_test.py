import requests
import json
import argparse
# -------------------------- Key Configuration (Replace with your information) --------------------------
api = "df9b430b0f8146ce9ef47e089ec77a06.4xsi3uw4ZD09Rzec"  # Your Zhipu API Key, keep it confidential
MODEL = "glm-4"     # Model name: Zhipu commonly used models - glm-4 (latest version), glm-3-turbo (lightweight version)
# ------------------------------------------------------------------------------

# -------------------------- 终端参数解析 --------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Zhipu LLM API Batch Calling (Single Few-Shot Template)")
    parser.add_argument("--prompt_json_path", type=str, default="./single_fewshot_prompts.json", help="JSON路径（含全局Few-Shot+待处理列表）")
    parser.add_argument("--temperature", type=float, default=0.7, help="模型输出随机性(0~1)")
    parser.add_argument("--max_tokens", type=int, default=512, help="模型最大输出长度")
    parser.add_argument("--response_save_path", type=str, default="./single_fewshot_responses.json", help="响应保存路径")
    return parser.parse_args()

# -------------------------- 拼接Few-Shot+输入文本 --------------------------
def build_core_prompt(global_fewshot, input_text):
    """
    用全局Few-Shot模板 + 单个输入文本，拼接核心Prompt
    :param global_fewshot: 全局Few-Shot配置（task_description + examples）
    :param input_text: 待分类的输入文本
    :return: 拼接后的核心Prompt
    """
    try:
        # 拼接示例部分
        examples_str = ""
        for idx, example in enumerate(global_fewshot["examples"], start=1):
            examples_str += f"示例{idx}：\n输入：{example['input_text']}\n标签：{example['label']}\n"
        
        # 拼接最终Prompt
        core_prompt = (
            f"{global_fewshot['task_description']}\n\n"
            f"参考示例：\n{examples_str}\n"
            f"请处理以下内容：{input_text}"
        )
        return core_prompt
    except KeyError as e:
        print(f"拼接Prompt失败：缺失字段 {e}")
        return None
    except Exception as e:
        print(f"拼接Prompt失败：{e}")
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
        response = requests.post(
            url=url,
            headers=headers,
            data=json.dumps(data),
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        if "choices" not in result or len(result["choices"]) == 0:
            return None, "未获取到模型回复"
        answer = result["choices"][0]["message"]["content"]
        return answer, result
    except Exception as e:
        return None, f"调用失败：{e}"

# -------------------------- 批量调用主逻辑 --------------------------
def zhipu_api_batch_call():
    args = parse_args()
    API_KEY = api  # 建议替换为自己的API Key
    MODEL_NAME = MODEL

    # 1. 读取JSON文件
    try:
        with open(args.prompt_json_path, "r", encoding="utf-8") as f:
            json_content = json.load(f)
        
        # 提取全局Few-Shot模板和待处理列表
        global_fewshot = json_content["global_fewshot"]
        to_process_list = json_content["to_process_list"]
        print(f"✅ 加载成功：全局Few-Shot模板1份，待处理文本{len(to_process_list)}条")
        print("-" * 60)
    except KeyError as e:
        print(f"❌ JSON结构错误：缺失字段 {e}（需包含global_fewshot/to_process_list）")
        return
    except Exception as e:
        print(f"❌ 读取JSON失败：{e}")
        return

    # 2. 批量处理每个输入文本
    batch_response = []
    for idx, item in enumerate(to_process_list, start=1):
        print(f"处理第{idx}条文本：{item['input_text'][:30]}...")
        
        # 拼接核心Prompt
        core_prompt = build_core_prompt(global_fewshot, item["input_text"])
        if not core_prompt:
            batch_response.append({
                "prompt_index": idx,
                "input_text": item["input_text"],
                "true_label": item.get("true_label"),
                "model_answer": None,
                "status": "failed",
                "error_msg": "核心Prompt拼接失败"
            })
            print(f"❌ 第{idx}条：Prompt拼接失败")
            print("-" * 60)
            continue

        # 调用API
        answer, full_response = zhipu_api_single_call(
            API_KEY, MODEL_NAME, core_prompt, args.temperature, args.max_tokens
        )

        # 记录结果
        single_response = {
            "prompt_index": idx,
            "input_text": item["input_text"],
            "true_label": item.get("true_label"),
            "core_prompt_used": core_prompt,
            "model_answer": answer,
            "full_response": full_response,
            "status": "success" if answer else "failed"
        }
        batch_response.append(single_response)

        # 打印结果
        if answer:
            print(f"✅ 第{idx}条模型回复：{answer}")
        else:
            print(f"❌ 第{idx}条调用失败：{full_response}")
        print("-" * 60)

    # 3. 保存批量响应
    try:
        with open(args.response_save_path, "w", encoding="utf-8") as f:
            json.dump(batch_response, f, ensure_ascii=False, indent=4)
        success_count = len([r for r in batch_response if r["status"] == "success"])
        print(f"\n📊 批量处理完成：成功{success_count}条，失败{len(batch_response)-success_count}条")
        print(f"💾 响应已保存至：{args.response_save_path}")
    except Exception as e:
        print(f"❌ 保存响应失败：{e}")

# -------------------------- 程序入口 --------------------------
if __name__ == "__main__":
    zhipu_api_batch_call()
'''
python few_shot_test.py --prompt_json_path ./few_shot_regression.json --temperature 0.5 --max_tokens 1024 --response_save_path ./few_shot_results.json

'''
