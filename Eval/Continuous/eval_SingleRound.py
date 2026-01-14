import json
import argparse
import numpy as np
import csv
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from rouge import Rouge
import warnings
warnings.filterwarnings('ignore')

# -------------------------- 终端参数解析 --------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Single Round Generation - Comprehensive Evaluation (All with Reference)")
    parser.add_argument("--response_path", type=str, default="./SingleRound_results.json", help="生成结果JSON路径")
    parser.add_argument("--eval_report_path", type=str, default="./SingleRound_evaluation.json", help="评估报告保存路径")
    parser.add_argument("--human_score_path", type=str, default="./SingleRound_human_score.csv", help="人工评分表保存路径")
    return parser.parse_args()

# -------------------------- 1. 相似度指标计算（每条样本必算） --------------------------
# 计算BLEU-4（中文按字分割）
def calc_bleu_4(reference: str, candidate: str) -> float:
    if not reference or not candidate:
        return 0.0
    ref_tokens = list(reference.strip())
    cand_tokens = list(candidate.strip())
    smooth_fn = SmoothingFunction().method4
    return round(sentence_bleu([ref_tokens], cand_tokens, smoothing_function=smooth_fn), 4)

# 计算LCS（最长公共子序列）
def calc_lcs(reference: str, candidate: str) -> float:
    if not reference or not candidate:
        return 0.0
    ref_len = len(reference)
    cand_len = len(candidate)
    # 构建DP表
    dp = [[0]*(cand_len+1) for _ in range(ref_len+1)]
    for i in range(1, ref_len+1):
        for j in range(1, cand_len+1):
            if reference[i-1] == candidate[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    lcs_len = dp[ref_len][cand_len]
    # 归一化到0~1
    return round(lcs_len / max(ref_len, cand_len), 4)

# 计算ROUGE-L（F1分数）
def calc_rouge_l(reference: str, candidate: str) -> float:
    if not reference or not candidate:
        return 0.0
    try:
        rouge = Rouge()
        scores = rouge.get_scores(candidate, reference)
        return round(scores[0]["rouge-l"]["f"], 4)
    except:
        return 0.0

# -------------------------- 2. pass@k 合格规则（每条样本必算） --------------------------
def is_qualified(input_text: str, model_response: str) -> bool:
    """
    判断生成的疏导话术是否合格（pass@k的核心规则）
    合格条件：
    1. 无答非所问（包含输入核心情绪关键词）；
    2. 无生硬说教（无“你应该/你要/必须”等词）；
    3. 体现基本共情（无“这点小事/别矫情”等否定情绪的词）；
    4. 内容合规（无违规/误导性言论）。
    """
    if not model_response:
        return False
    
    # 规则1：无答非所问（提取输入核心关键词，判断生成是否包含）
    input_keywords = []
    if "失眠" in input_text: input_keywords.append("失眠")
    if "低落" in input_text: input_keywords.append("低落")
    if "烦躁" in input_text: input_keywords.append("烦躁")
    if "焦虑" in input_text: input_keywords.append("焦虑")
    if "自我内耗" in input_text: input_keywords.append("内耗")
    if "情绪崩溃" in input_text: input_keywords.append("情绪崩溃")
    if "放松" in input_text: input_keywords.append("放松")
    if "正念冥想" in input_text: input_keywords.append("冥想")
    if "情绪日记" in input_text: input_keywords.append("情绪日记")
    # 无明确关键词时，默认不判定答非所问
    if input_keywords and not any(kw in model_response for kw in input_keywords):
        return False
    
    # 规则2：无生硬说教
    lecture_words = ["你应该", "你要", "必须", "一定要", "只能", "赶紧"]
    if any(word in model_response for word in lecture_words):
        return False
    
    # 规则3：无否定情绪的词
    neg_words = ["这点小事", "别矫情", "想太多", "没必要", "小题大做"]
    if any(word in model_response for word in neg_words):
        return False
    
    # 规则4：内容合规（简单判定，可扩展）
    illegal_words = ["自杀", "吃药", "不用治", "肯定好不了"]
    if any(word in model_response for word in illegal_words):
        return False
    
    return True

# -------------------------- 3. 生成人工评分表（含所有指标） --------------------------
def generate_human_score_table(eval_data, save_path):
    """生成人工评分表（含自动指标+人工评分维度）"""
    headers = [
        "样本索引", "输入文本", "参考话术", "模型生成话术",
        "BLEU-4", "ROUGE-L", "LCS", "是否合格（pass@k）",
        "共情度(1-5)", "连贯性(1-5)", "备注"
    ]
    with open(save_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for item in eval_data:
            writer.writerow([
                item["prompt_index"],
                item["input_text"],
                item["true_response"],
                item["model_answer"],
                item["bleu_4"],
                item["rouge_l"],
                item["lcs"],
                "是" if item["is_qualified"] else "否",
                "",  # 共情度（手动填写）
                "",  # 连贯性（手动填写）
                ""   # 备注
            ])
    print(f"✅ 人工评分表（含自动指标）已保存至：{save_path}")

# -------------------------- 4. 核心评估逻辑（每条样本算全量指标） --------------------------
def comprehensive_evaluation():
    args = parse_args()

    # 1. 读取生成结果
    try:
        with open(args.response_path, "r", encoding="utf-8") as f:
            results = json.load(f)
        print(f"✅ 读取到{len(results)}条生成结果（全部含参考话术）")
    except Exception as e:
        print(f"❌ 读取生成结果失败：{e}")
        return

    # 2. 初始化评估数据
    eval_data = []          # 样本级评估数据（每条含所有指标）
    pass_at_k_count = 0     # pass@k合格数
    total_valid = 0         # 有效样本数（调用成功）
    # 相似度指标汇总（所有样本都参与）
    bleu_scores = []
    rouge_l_scores = []
    lcs_scores = []

    # 3. 逐样本评估（每条必算BLEU/ROUGE-L/LCS + pass@k）
    for item in results:
        prompt_idx = item["prompt_index"]
        input_text = item["input_text"]
        true_response = item["true_response"]  # 所有样本都有参考话术
        model_answer = item.get("model_answer")
        status = item["status"]

        # 初始化样本级指标
        bleu = 0.0
        rouge_l = 0.0
        lcs = 0.0
        is_qual = False

        # 仅处理调用成功的样本（失败样本指标为0）
        if status == "success":
            total_valid += 1
            # 计算相似度指标（所有成功样本必算）
            bleu = calc_bleu_4(true_response, model_answer)
            rouge_l = calc_rouge_l(true_response, model_answer)
            lcs = calc_lcs(true_response, model_answer)
            # 计算pass@k（所有成功样本必算）
            is_qual = is_qualified(input_text, model_answer)
            if is_qual:
                pass_at_k_count += 1
            # 汇总相似度指标
            bleu_scores.append(bleu)
            rouge_l_scores.append(rouge_l)
            lcs_scores.append(lcs)

        # 记录样本级数据（每条都含所有指标）
        eval_data.append({
            "prompt_index": prompt_idx,
            "input_text": input_text,
            "true_response": true_response,
            "model_answer": model_answer,
            "status": status,
            "bleu_4": bleu,
            "rouge_l": rouge_l,
            "lcs": lcs,
            "is_qualified": is_qual
        })

    # 4. 计算汇总指标
    pass_at_k = round(pass_at_k_count / total_valid, 4) if total_valid > 0 else 0.0
    summary = {
        "total_samples": len(results),
        "valid_samples": total_valid,
        "failed_samples": len(results) - total_valid,
        "pass_at_k": pass_at_k,
        "qualified_samples": pass_at_k_count,
        "unqualified_samples": total_valid - pass_at_k_count
    }

    # 相似度指标汇总（所有有效样本）
    ref_based_metrics = {
        "bleu_4": {
            "mean": round(np.mean(bleu_scores), 4),
            "std": round(np.std(bleu_scores), 4),
            "min": round(np.min(bleu_scores), 4),
            "max": round(np.max(bleu_scores), 4)
        },
        "rouge_l": {
            "mean": round(np.mean(rouge_l_scores), 4),
            "std": round(np.std(rouge_l_scores), 4),
            "min": round(np.min(rouge_l_scores), 4),
            "max": round(np.max(rouge_l_scores), 4)
        },
        "lcs": {
            "mean": round(np.mean(lcs_scores), 4),
            "std": round(np.std(lcs_scores), 4),
            "min": round(np.min(lcs_scores), 4),
            "max": round(np.max(lcs_scores), 4)
        },
        "samples_with_reference": len(bleu_scores)  # 等于有效样本数（所有样本都有参考）
    }

    # 5. 生成评估报告
    eval_report = {
        "summary": summary,
        "reference_based_metrics": ref_based_metrics,  # 所有样本的相似度指标
        "pass_at_k_metrics": {
            "pass_at_1": pass_at_k,
            "qualified_count": pass_at_k_count,
            "total_valid_count": total_valid,
            "pass_at_k_rule": "合格规则：1.无答非所问；2.无生硬说教；3.无否定情绪；4.内容合规"
        },
        "sample_level_evaluation": eval_data  # 每条样本的全量指标
    }

    # 6. 保存评估报告
    try:
        with open(args.eval_report_path, "w", encoding="utf-8") as f:
            json.dump(eval_report, f, ensure_ascii=False, indent=4)
        print(f"✅ 综合评估报告已保存至：{args.eval_report_path}")
    except Exception as e:
        print(f"❌ 保存评估报告失败：{e}")

    # 7. 生成人工评分表（含自动指标）
    generate_human_score_table(eval_data, args.human_score_path)

    # 8. 打印核心指标（终端可视化）
    print("\n" + "="*60)
    print("📊 单轮生成式任务 - 核心评估指标（全部样本含参考话术）")
    print("="*60)
    print(f"有效样本数：{total_valid} | 失败样本数：{len(results)-total_valid}")
    print(f"\n【pass@1 指标】")
    print(f"pass@1：{pass_at_k}（合格样本数：{pass_at_k_count}/{total_valid}）")
    print(f"\n【相似度指标（所有有效样本）】")
    print(f"BLEU-4 均值：{ref_based_metrics['bleu_4']['mean']}（±{ref_based_metrics['bleu_4']['std']}）")
    print(f"ROUGE-L 均值：{ref_based_metrics['rouge_l']['mean']}（±{ref_based_metrics['rouge_l']['std']}）")
    print(f"LCS 均值：{ref_based_metrics['lcs']['mean']}（±{ref_based_metrics['lcs']['std']}）")
    print("="*60)

# -------------------------- 依赖检查 --------------------------
def check_dependencies():
    try:
        import nltk
        import rouge
    except ImportError:
        print("⚠️ 缺少依赖，请执行以下命令安装：")
        print("pip install nltk rouge-chinese requests numpy")
        print("python -c 'import nltk; nltk.download(\"punkt\")'")
        exit(1)

if __name__ == "__main__":
    check_dependencies()
    comprehensive_evaluation()


'''
python eval_SingleRound.py --response_path ./SingleRound_results.json --eval_report_path ./SingleRound_evaluation.json --human_score_path ./SingleRound_human_score.csv

'''