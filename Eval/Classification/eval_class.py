import json
import argparse
import numpy as np
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix
)
import warnings
warnings.filterwarnings('ignore')

# -------------------------- 终端参数解析 --------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Emotion Classification Result Evaluator (Single Few-Shot Template)")
    parser.add_argument("--response_json_path", type=str, 
                        default="./few_shot_results.json",  # 默认匹配你的结果文件命名
                        help="Path to API batch response JSON file")
    parser.add_argument("--output_eval_path", type=str, 
                        default="./few_shot_evaluation.json", 
                        help="Path to save evaluation report")
    return parser.parse_args()

# -------------------------- 模型输出标签清洗 --------------------------
def clean_model_label(model_answer, valid_labels=["积极", "消极", "中性"]):
    """
    清洗模型输出，提取纯情感标签（处理模型可能输出的冗余文本）
    :param model_answer: 模型原始输出文本
    :param valid_labels: 有效标签列表
    :return: 清洗后的标签 / None（无匹配标签）
    """
    if not model_answer:
        return None
    
    # 转小写+去除空格/换行，提升匹配鲁棒性
    clean_answer = model_answer.strip().replace(" ", "").replace("\n", "")
    
    # 优先匹配完整标签
    for label in valid_labels:
        if label in clean_answer:
            return label
    
    # 无匹配标签
    return None

# -------------------------- 提取评估所需数据 --------------------------
def extract_evaluation_data(response_list, valid_labels=["积极", "消极", "中性"]):
    """
    从新结构的批量响应中提取真实标签、预测标签、待分类文本
    适配新脚本输出的字段：prompt_index/input_text/true_label/model_answer/status
    :param response_list: 批量响应列表
    :param valid_labels: 有效标签列表
    :return: 真实标签列表、预测标签列表、文本列表、错误信息列表
    """
    true_labels = []
    pred_labels = []
    text_list = []
    error_records = []

    for idx, item in enumerate(response_list, start=1):
        # 跳过调用失败的条目
        if item["status"] == "failed":
            error_records.append(f"第{item['prompt_index']}条：API调用失败 - {item.get('full_response', '未知错误')}")
            continue
        
        # 提取真实标签
        true_label = item.get("true_label")
        if not true_label:
            error_records.append(f"第{item['prompt_index']}条：缺少true_label字段")
            continue
        
        # 验证真实标签有效性
        if true_label not in valid_labels:
            error_records.append(f"第{item['prompt_index']}条：无效真实标签 - {true_label}")
            continue
        
        # 清洗模型预测标签
        model_answer = item.get("model_answer")
        pred_label = clean_model_label(model_answer, valid_labels)
        if not pred_label:
            error_records.append(f"第{item['prompt_index']}条：模型输出无有效标签 - 原始输出：{model_answer[:50] if model_answer else '空'}...")
            continue
        
        # 收集有效数据
        true_labels.append(true_label)
        pred_labels.append(pred_label)
        text_list.append(item["input_text"])

    return true_labels, pred_labels, text_list, error_records

# -------------------------- 计算评估指标 --------------------------
def calculate_metrics(true_labels, pred_labels, valid_labels=["积极", "消极", "中性"]):
    """
    计算分类评估指标（逻辑不变，适配新数据）
    """
    # 总体准确率
    accuracy = accuracy_score(true_labels, pred_labels)
    
    # 分类报告（精确率、召回率、F1）
    cls_report = classification_report(
        true_labels, pred_labels, 
        labels=valid_labels,
        target_names=valid_labels,
        output_dict=True
    )
    
    # 混淆矩阵
    cm = confusion_matrix(true_labels, pred_labels, labels=valid_labels)
    cm_dict = {
        "labels": valid_labels,
        "matrix": cm.tolist()
    }
    
    # 整理指标
    metrics = {
        "overall_accuracy": round(accuracy, 4),
        "classification_report": {
            label: {
                "precision": round(cls_report[label]["precision"], 4),
                "recall": round(cls_report[label]["recall"], 4),
                "f1_score": round(cls_report[label]["f1-score"], 4),
                "support": cls_report[label]["support"]
            } for label in valid_labels
        },
        "macro_average": {
            "precision": round(cls_report["macro avg"]["precision"], 4),
            "recall": round(cls_report["macro avg"]["recall"], 4),
            "f1_score": round(cls_report["macro avg"]["f1-score"], 4),
            "support": cls_report["macro avg"]["support"]
        },
        "weighted_average": {
            "precision": round(cls_report["weighted avg"]["precision"], 4),
            "recall": round(cls_report["weighted avg"]["recall"], 4),
            "f1_score": round(cls_report["weighted avg"]["f1-score"], 4),
            "support": cls_report["weighted avg"]["support"]
        },
        "confusion_matrix": cm_dict
    }
    
    return metrics

# -------------------------- 生成评估报告 --------------------------
def generate_evaluation_report():
    args = parse_args()
    valid_labels = ["积极", "消极", "中性"]
    
    # 1. 读取响应文件（你的few_shot_results.json）
    try:
        with open(args.response_json_path, "r", encoding="utf-8") as f:
            response_list = json.load(f)
        print(f"✅ 成功读取响应文件，共{len(response_list)}条记录")
    except Exception as e:
        print(f"❌ 读取响应文件失败：{e}")
        return
    
    # 2. 提取评估数据（适配新字段）
    true_labels, pred_labels, text_list, error_records = extract_evaluation_data(
        response_list, valid_labels
    )
    
    # 输出错误记录
    if error_records:
        print(f"⚠️  共{len(error_records)}条无效记录：")
        for err in error_records:
            print(f"   - {err}")
    
    # 无有效评估数据时退出
    if len(true_labels) == 0:
        print("❌ 无有效评估数据，退出评估")
        return
    print(f"✅ 有效评估数据：{len(true_labels)}条")
    
    # 3. 计算评估指标
    metrics = calculate_metrics(true_labels, pred_labels, valid_labels)
    
    # 4. 整理完整报告
    evaluation_report = {
        "evaluation_summary": {
            "total_records": len(response_list),
            "invalid_records": len(error_records),
            "valid_evaluation_records": len(true_labels),
            "valid_labels": valid_labels
        },
        "metrics": metrics,
        "error_records": error_records,
        "sample_details": [
            {
                "text": text_list[i],
                "true_label": true_labels[i],
                "pred_label": pred_labels[i],
                "is_correct": true_labels[i] == pred_labels[i]
            } for i in range(len(text_list))
        ]
    }
    
    # 5. 保存评估报告
    try:
        with open(args.output_eval_path, "w", encoding="utf-8") as f:
            json.dump(evaluation_report, f, ensure_ascii=False, indent=4)
        print(f"✅ 评估报告已保存至：{args.output_eval_path}")
    except Exception as e:
        print(f"❌ 保存评估报告失败：{e}")
        return
    
    # 6. 打印关键指标（终端可视化）
    print("\n" + "="*60)
    print("📊 情感分类评估关键指标")
    print("="*60)
    print(f"总体准确率: {metrics['overall_accuracy']:.2%}")
    print("\n📈 各类别详细指标：")
    for label in valid_labels:
        print(f"\n{label}：")
        print(f"  精确率: {metrics['classification_report'][label]['precision']:.2%}")
        print(f"  召回率: {metrics['classification_report'][label]['recall']:.2%}")
        print(f"  F1值: {metrics['classification_report'][label]['f1_score']:.2%}")
        print(f"  样本数: {metrics['classification_report'][label]['support']}")
    print("\n🔍 混淆矩阵：")
    print("标签顺序：", metrics['confusion_matrix']['labels'])
    for row in metrics['confusion_matrix']['matrix']:
        print(f"  {row}")
    print("="*60)

# -------------------------- 程序入口 --------------------------
if __name__ == "__main__":
    generate_evaluation_report()


'''
python eval_class.py --response_json_path ./few_shot_results.json --output_eval_path ./few_shot_evaluation.json

'''