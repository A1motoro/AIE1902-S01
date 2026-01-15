"""
Zhipu API调用服务
封装原有的API调用逻辑
"""
import requests
import json
from app.config import Config

class ZhipuService:
    """Zhipu API服务类"""
    
    @staticmethod
    def extract_core_prompt(prompt_item):
        """
        自动识别Prompt类型并提取核心内容（无type字段）
        :param prompt_item: 单个Prompt字典
        :return: 核心prompt内容 / None（提取失败）
        """
        try:
            # 1. 简单单Prompt（只有"prompt"字段）
            if "prompt" in prompt_item and len(prompt_item.keys()) == 1:
                return prompt_item["prompt"]

            # 2. 对话Prompt（有"dialog_history"字段）
            elif "dialog_history" in prompt_item:
                role_setting = prompt_item.get("role_setting", "")
                dialog_history = prompt_item["dialog_history"]
                current_prompt = prompt_item["current_prompt"]

                history_str = ""
                for dialog in dialog_history:
                    history_str += f"{dialog['speaker']}: {dialog['content']}\n"

                core_prompt = f"{role_setting}\n\n对话历史：\n{history_str}\n当前问题：{current_prompt}"
                return core_prompt

            # 3. Few-Shot Prompt（有"examples"字段）
            elif "examples" in prompt_item:
                task_desc = prompt_item["task_description"]
                examples = prompt_item["examples"]
                to_process = prompt_item["to_process_prompt"]

                examples_str = ""
                for idx, example in enumerate(examples, start=1):
                    examples_str += f"示例{idx}：\n输入：{example['input_text']}\n标签：{example['label']}\n"

                core_prompt = f"{task_desc}\n\n参考示例：\n{examples_str}\n请处理以下内容：{to_process}"
                return core_prompt

            # 4. 格式约束Prompt（有"format_constraint"字段）
            elif "format_constraint" in prompt_item:
                prompt_content = prompt_item["prompt_content"]
                format_constraint = prompt_item["format_constraint"]
                output_format = prompt_item.get("output_format", "")
                core_prompt = f"{prompt_content}\n输出格式要求：{output_format}\n格式约束：{format_constraint}"
                return core_prompt

            # 5. 任务配置Prompt（有"model_params"和"output_format"字段）
            elif "model_params" in prompt_item and "output_format" in prompt_item:
                prompt_content = prompt_item["prompt_content"]
                output_format = prompt_item["output_format"]
                core_prompt = f"{prompt_content}\n输出格式要求：{output_format}"
                return core_prompt

            # 6. 基础元信息Prompt（只有"prompt_content"字段）
            elif "prompt_content" in prompt_item:
                return prompt_item["prompt_content"]

            # 7. 未知类型
            else:
                raise ValueError("Unknown Prompt type: no matching field features")

        except KeyError as e:
            return None
        except Exception as e:
            return None
    
    @staticmethod
    def single_call(prompt, api_key=None, model_name=None, temperature=None, max_tokens=None):
        """
        单次API调用
        :param prompt: 用户输入的prompt（字符串或消息列表）
        :param api_key: API密钥（可选，默认使用配置）
        :param model_name: 模型名称（可选）
        :param temperature: 温度参数（可选）
        :param max_tokens: 最大token数（可选）
        :return: (answer, full_response) 或 (None, error_msg)
        """
        api_key = api_key or Config.ZHIPU_API_KEY
        model_name = model_name or Config.DEFAULT_MODEL
        temperature = temperature if temperature is not None else Config.DEFAULT_TEMPERATURE
        max_tokens = max_tokens or Config.DEFAULT_MAX_TOKENS
        
        url = Config.ZHIPU_API_URL
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        # 处理prompt格式：支持字符串或消息列表
        if isinstance(prompt, str):
            messages = [{"role": "user", "content": prompt}]
        elif isinstance(prompt, list):
            messages = prompt
        else:
            return None, "Invalid prompt format"
        
        data = {
            "model": model_name,
            "messages": messages,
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
            
        except requests.exceptions.RequestException as e:
            return None, f"Request failed: {str(e)}"
        except Exception as e:
            return None, f"Call failed: {str(e)}"
    
    @staticmethod
    def batch_call(prompt_list, api_key=None, model_name=None, temperature=None, max_tokens=None):
        """
        批量API调用
        :param prompt_list: Prompt列表（每个可以是字典或字符串）
        :param api_key: API密钥（可选）
        :param model_name: 模型名称（可选）
        :param temperature: 温度参数（可选）
        :param max_tokens: 最大token数（可选）
        :return: 批量响应列表
        """
        batch_response = []
        
        for idx, prompt_item in enumerate(prompt_list, start=1):
            # 如果是字符串，直接使用
            if isinstance(prompt_item, str):
                core_prompt = prompt_item
            # 如果是字典，提取核心prompt
            elif isinstance(prompt_item, dict):
                core_prompt = ZhipuService.extract_core_prompt(prompt_item)
                if not core_prompt:
                    batch_response.append({
                        "prompt_index": idx,
                        "prompt_item": prompt_item,
                        "model_answer": None,
                        "status": "failed",
                        "error_msg": "Core prompt extraction failed"
                    })
                    continue
            else:
                batch_response.append({
                    "prompt_index": idx,
                    "prompt_item": prompt_item,
                    "model_answer": None,
                    "status": "failed",
                    "error_msg": "Invalid prompt format"
                })
                continue
            
            # 调用API
            answer, full_response = ZhipuService.single_call(
                core_prompt, api_key, model_name, temperature, max_tokens
            )
            
            # 记录结果
            single_response = {
                "prompt_index": idx,
                "prompt_item": prompt_item if isinstance(prompt_item, dict) else {"prompt": prompt_item},
                "core_prompt_used": core_prompt,
                "model_answer": answer,
                "full_response": full_response if answer else {"error": str(full_response)},
                "status": "success" if answer else "failed"
            }
            batch_response.append(single_response)
        
        return batch_response
