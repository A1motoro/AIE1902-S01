import requests
import json
import argparse

# -------------------------- Key Configuration (Replace with your information) --------------------------
api = "7afd5e4b2d034c7bb78f52bcae10a3c4.JQH7MaLmRaVnCLD5"  # Your Zhipu API Key, keep it confidential
MODEL = "glm-4"     # Model name: Zhipu commonly used models - glm-4 (latest version), glm-3-turbo (lightweight version)
# ------------------------------------------------------------------------------


# -------------------------- Terminal Parameter Parsing --------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Zhipu LLM API Batch Calling Tool (No Type Field Required)")
    parser.add_argument("--prompt_json_path", type=str, default="./batch_all_types_no_type_prompts.json", help="Local multi-type Prompt JSON file path (no type field)")
    parser.add_argument("--temperature", type=float, default=0.7, help="Model output randomness (0~1)")
    parser.add_argument("--max_tokens", type=int, default=512, help="Model maximum output length")
    parser.add_argument("--response_save_path", type=str, default="./no_type_batch_response.json", help="Batch response save path")
    return parser.parse_args()

# -------------------------- Core Prompt Content Extraction (No Type Field) --------------------------
def extract_core_prompt(prompt_item):
    """
    Automatically identify Prompt type by field features and extract core content (no type field needed)
    :param prompt_item: Single Prompt dict from JSON (no type field)
    :return: Core prompt content (str) / None (if extraction fails)
    """
    try:
        # 1. Judge Simple Single Prompt (only has "prompt" field, priority highest)
        if "prompt" in prompt_item and len(prompt_item.keys()) == 1:
            return prompt_item["prompt"]

        # 2. Judge Conversational Prompt (has "dialog_history" field)
        elif "dialog_history" in prompt_item:
            role_setting = prompt_item.get("role_setting", "")
            dialog_history = prompt_item["dialog_history"]
            current_prompt = prompt_item["current_prompt"]

            # Splice dialog history
            history_str = ""
            for dialog in dialog_history:
                history_str += f"{dialog['speaker']}: {dialog['content']}\n"

            # Splice core prompt
            core_prompt = f"{role_setting}\n\n对话历史：\n{history_str}\n当前问题：{current_prompt}"
            return core_prompt

        # 3. Judge Few-Shot Prompt (has "examples" field)
        elif "examples" in prompt_item:
            task_desc = prompt_item["task_description"]
            examples = prompt_item["examples"]
            to_process = prompt_item["to_process_prompt"]

            # Splice examples
            examples_str = ""
            for idx, example in enumerate(examples, start=1):
                examples_str += f"示例{idx}：\n输入：{example['input_text']}\n标签：{example['label']}\n"

            # Splice core prompt
            core_prompt = f"{task_desc}\n\n参考示例：\n{examples_str}\n请处理以下内容：{to_process}"
            return core_prompt

        # 4. Judge Format-Constrained Prompt (has "format_constraint" field)
        elif "format_constraint" in prompt_item:
            prompt_content = prompt_item["prompt_content"]
            format_constraint = prompt_item["format_constraint"]
            output_format = prompt_item.get("output_format", "")
            core_prompt = f"{prompt_content}\n输出格式要求：{output_format}\n格式约束：{format_constraint}"
            return core_prompt

        # 5. Judge Task Config Prompt (has "model_params" and "output_format" fields)
        elif "model_params" in prompt_item and "output_format" in prompt_item:
            prompt_content = prompt_item["prompt_content"]
            output_format = prompt_item["output_format"]
            core_prompt = f"{prompt_content}\n输出格式要求：{output_format}"
            return core_prompt

        # 6. Judge Basic Meta-Info Prompt (only has "prompt_content" and other meta fields)
        elif "prompt_content" in prompt_item:
            return prompt_item["prompt_content"]

        # 7. Unknown Prompt type (no matching fields)
        else:
            raise ValueError("Unknown Prompt type: no matching field features")

    except KeyError as e:
        print(f"Missing required field for Prompt extraction: {e}")
        return None
    except Exception as e:
        print(f"Failed to extract core Prompt: {e}")
        return None

# -------------------------- Single API Call --------------------------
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
            return None, "No model reply obtained"
        answer = result["choices"][0]["message"]["content"]
        return answer, result
    except Exception as e:
        return None, f"Call failed: {e}"

# -------------------------- Batch Call for Multi-Type Prompts (No Type Field) --------------------------
def zhipu_api_batch_call():
    args = parse_args()
    API_KEY = api
    MODEL_NAME = MODEL

    # Read JSON file
    try:
        with open(args.prompt_json_path, "r", encoding="utf-8") as f:
            json_content = json.load(f)

        # Get batch tasks (support single/multi Prompt)
        if "batch_tasks" in json_content:
            prompt_list = json_content["batch_tasks"]
        else:
            prompt_list = [json_content]  # Single Prompt wrap into list

        print(f"Successfully loaded {len(prompt_list)} Prompts (no type field)")
        print("-" * 50)

    except Exception as e:
        print(f"Failed to read JSON file: {e}")
        return

    # Batch process Prompts
    batch_response = []
    for idx, prompt_item in enumerate(prompt_list, start=1):
        print(f"Processing {idx}th Prompt")
        # Extract core prompt content (auto identify type by fields)
        core_prompt = extract_core_prompt(prompt_item)
        if not core_prompt:
            print(f"{idx}th Prompt core content extraction failed")
            batch_response.append({
                "prompt_index": idx,
                "prompt_item": prompt_item,
                "model_answer": None,
                "status": "failed",
                "error_msg": "Core prompt extraction failed"
            })
            print("-" * 50)
            continue

        # Call API
        answer, full_response = zhipu_api_single_call(API_KEY, MODEL_NAME, core_prompt, args.temperature, args.max_tokens)
        # Record result
        single_response = {
            "prompt_index": idx,
            "prompt_item": prompt_item,
            "core_prompt_used": core_prompt,
            "model_answer": answer,
            "full_response": full_response,
            "status": "success" if answer else "failed"
        }
        batch_response.append(single_response)

        # Print result
        if answer:
            print(f"{idx}th Model Answer:\n{answer}")
        else:
            print(f"{idx}th Prompt call failed: {full_response}")
        print("-" * 50)

    # Save batch response
    try:
        with open(args.response_save_path, "w", encoding="utf-8") as f:
            json.dump(batch_response, f, ensure_ascii=False, indent=4)
        print(f"All responses saved to: {args.response_save_path}")
        success_count = len([r for r in batch_response if r["status"] == "success"])
        print(f"Batch process completed: {success_count} succeeded, {len(batch_response)-success_count} failed")
    except Exception as e:
        print(f"Failed to save responses: {e}")

# -------------------------- Program Entry --------------------------
if __name__ == "__main__":
    zhipu_api_batch_call()


#利用终端运行代码(run the code in Terminal)
'''
python api_calling.py --prompt_json_path ./my_prompts.json --temperature 0.5 --max_tokens 1024 --response_save_path ./my_batch_responses.json

python api_calling.py --prompt_json_path ./batch_all_types_prompts.json --temperature 0.5 --max_tokens 1024 --response_save_path ./my_batch_responses.json
'''