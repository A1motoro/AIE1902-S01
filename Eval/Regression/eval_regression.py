import json
import argparse
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

# -------------------------- 终端参数解析 --------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Regression Task Evaluator (Compatible with Classification Script)")
    parser.add_argument("--response_json_path", type=str, 
                        default="./few_shot_regression_results.json", 
                        help="Path to regression response JSON file")
    parser.add_argument("--output_eval_path", type=str, 
                        default="./regression_evaluation.json", 
                        help="Path to save regression evaluation report")
    return parser.parse_args()

# -------------------------- 提取模型输出的数值评分 --------------------------
def extract_numeric_score(model_answer, min_score=0, max_score=10):
    """清洗模型输出，提取0-10之间的数值"""
    if not model_answer:
        return None
    import re
    num_pattern = re.compile(r'(\d+\.?\d*)')
    num_matches = num_pattern.findall(model_answer)
    if not num_matches:
        return None
    try:
        score = float(num_matches[0])
        score = max(min_score, min(score, max_score))
        return score
    except ValueError:
        return None

# -------------------------- 提取评估数据（适配分类脚本的字段） --------------------------
def extract_evaluation_data(response_list):
    true_scores = []
    pred_scores = []
    text_list = []
    error_records = []

    for idx, item in enumerate(response_list, start=1):
        if item["status"] == "failed":
            error_records.append(f"第{item['prompt_index']}条：API调用失败 - {item.get('full_response', '未知错误')}")
            continue
        
        # 读取分类脚本里的true_label字段（存真实评分）
        true_score = item.get("true_label")
        if true_score is None:
            error_records.append(f"第{item['prompt_index']}条：缺少true_label字段")
            continue
        if not isinstance(true_score, (int, float)) or true_score < 0 or true_score > 10:
            error_records.append(f"第{item['prompt_index']}条：无效真实评分 - {true_score}（需0-10的数字）")
            continue
        
        # 提取模型预测评分
        model_answer = item.get("model_answer")
        pred_score = extract_numeric_score(model_answer)
        if pred_score is None:
            error_records.append(f"第{item['prompt_index']}条：模型输出无有效数值 - 原始输出：{model_answer[:50] if model_answer else '空'}...")
            continue
        
        true_scores.append(true_score)
        pred_scores.append(pred_score)
        text_list.append(item["input_text"])

    return np.array(true_scores), np.array(pred_scores), text_list, error_records

# -------------------------- 计算回归指标 --------------------------
def calculate_regression_metrics(true_scores, pred_scores):
    mae = mean_absolute_error(true_scores, pred_scores)
    mse = mean_squared_error(true_scores, pred_scores)
    rmse = np.sqrt(mse)
    r2 = r2_score(true_scores, pred_scores)
    
    metrics = {
        "mean_absolute_error (MAE)": round(mae, 4),
        "mean_squared_error (MSE)": round(mse, 4),
        "root_mean_squared_error (RMSE)": round(rmse, 4),
        "r2_score (R²)": round(r2, 4),
        "statistical_info": {
            "true_score_mean": round(float(np.mean(true_scores)), 4),
            "true_score_std": round(float(np.std(true_scores)), 4),
            "pred_score_mean": round(float(np.mean(pred_scores)), 4),
            "pred_score_std": round(float(np.std(pred_scores)), 4),
            "sample_count": len(true_scores)
        }
    }
    return metrics

# -------------------------- 生成评估报告 --------------------------
def generate_regression_report():
    args = parse_args()
    
    # 1. 读取响应文件
    try:
        with open(args.response_json_path, "r", encoding="utf-8") as f:
            response_list = json.load(f)
        print(f"✅ 成功读取响应文件，共{len(response_list)}条记录")
    except Exception as e:
        print(f"❌ 读取响应文件失败：{e}")
        return
    
    # 2. 提取评估数据
    true_scores, pred_scores, text_list, error_records = extract_evaluation_data(response_list)
    if error_records:
        print(f"⚠️  共{len(error_records)}条无效记录：")
        for err in error_records:
            print(f"   - {err}")
    if len(true_scores) == 0:
        print("❌ 无有效评估数据，退出评估")
        return
    print(f"✅ 有效评估数据：{len(true_scores)}条")
    
    # 3. 计算指标
    metrics = calculate_regression_metrics(true_scores, pred_scores)
    
    # 4. 保存报告
    evaluation_report = {
        "evaluation_summary": {
            "total_records": len(response_list),
            "invalid_records": len(error_records),
            "valid_evaluation_records": len(true_scores),
            "score_range": "0-10 (0=无低落，10=极度低落)"
        },
        "regression_metrics": metrics,
        "error_records": error_records,
        "sample_details": [
            {
                "text": text_list[i],
                "true_score": float(true_scores[i]),
                "pred_score": float(pred_scores[i]),
                "absolute_error": round(float(abs(true_scores[i] - pred_scores[i])), 4)
            } for i in range(len(text_list))
        ]
    }
    
    try:
        with open(args.output_eval_path, "w", encoding="utf-8") as f:
            json.dump(evaluation_report, f, ensure_ascii=False, indent=4)
        print(f"✅ 回归评估报告已保存至：{args.output_eval_path}")
    except Exception as e:
        print(f"❌ 保存评估报告失败：{e}")
        return
    
    # 5. 打印关键指标
    print("\n" + "="*60)
    print("📊 情绪低落评分回归评估关键指标")
    print("="*60)
    print(f"平均绝对误差 (MAE)：{metrics['mean_absolute_error (MAE)']}（越小越好）")
    print(f"均方根误差 (RMSE)：{metrics['root_mean_squared_error (RMSE)']}（越小越好）")
    print(f"决定系数 (R²)：{metrics['r2_score (R²)']}（越接近1越好）")
    print("="*60)

if __name__ == "__main__":
    generate_regression_report()


'''
python eval_regression.py --response_json_path ./few_shot_results.json --output_eval_path ./regression_evaluation.json

'''