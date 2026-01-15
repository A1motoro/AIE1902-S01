"""
评估服务
封装分类、连续生成、回归任务的评估逻辑
"""
import json
import re
import numpy as np
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    mean_absolute_error, mean_squared_error, r2_score
)
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from rouge import Rouge
from app.config import Config
import warnings
warnings.filterwarnings('ignore')

class EvaluationService:
    """评估服务类"""
    
    @staticmethod
    def clean_classification_label(model_answer, valid_labels=None):
        """
        清洗分类标签
        :param model_answer: 模型输出
        :param valid_labels: 有效标签列表
        :return: 清洗后的标签 / None
        """
        if valid_labels is None:
            valid_labels = Config.CLASSIFICATION_LABELS
        
        if not model_answer:
            return None
        
        clean_answer = model_answer.strip().replace(" ", "").replace("\n", "")
        
        for label in valid_labels:
            if label in clean_answer:
                return label
        
        return None
    
    @staticmethod
    def extract_numeric_score(model_answer, min_score=None, max_score=None):
        """
        提取数值评分（用于回归任务）
        :param model_answer: 模型输出
        :param min_score: 最小分数
        :param max_score: 最大分数
        :return: 数值分数 / None
        """
        if min_score is None:
            min_score = Config.REGRESSION_MIN_SCORE
        if max_score is None:
            max_score = Config.REGRESSION_MAX_SCORE
        
        if not model_answer:
            return None
        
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
    
    @staticmethod
    def evaluate_classification(response_list, valid_labels=None):
        """
        分类任务评估
        :param response_list: 响应列表
        :param valid_labels: 有效标签列表
        :return: 评估报告字典
        """
        if valid_labels is None:
            valid_labels = Config.CLASSIFICATION_LABELS
        
        true_labels = []
        pred_labels = []
        text_list = []
        error_records = []
        
        for item in response_list:
            if item.get("status") == "failed":
                error_records.append(f"第{item.get('prompt_index', '?')}条：API调用失败")
                continue
            
            true_label = item.get("true_label")
            if not true_label or true_label not in valid_labels:
                error_records.append(f"第{item.get('prompt_index', '?')}条：无效真实标签")
                continue
            
            model_answer = item.get("model_answer")
            pred_label = EvaluationService.clean_classification_label(model_answer, valid_labels)
            if not pred_label:
                error_records.append(f"第{item.get('prompt_index', '?')}条：模型输出无有效标签")
                continue
            
            true_labels.append(true_label)
            pred_labels.append(pred_label)
            text_list.append(item.get("input_text", ""))
        
        if len(true_labels) == 0:
            return {
                "error": "无有效评估数据",
                "error_records": error_records
            }
        
        # 计算指标
        accuracy = accuracy_score(true_labels, pred_labels)
        cls_report = classification_report(
            true_labels, pred_labels,
            labels=valid_labels,
            target_names=valid_labels,
            output_dict=True
        )
        cm = confusion_matrix(true_labels, pred_labels, labels=valid_labels)
        
        return {
            "evaluation_summary": {
                "total_records": len(response_list),
                "invalid_records": len(error_records),
                "valid_evaluation_records": len(true_labels),
                "valid_labels": valid_labels
            },
            "metrics": {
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
                "confusion_matrix": {
                    "labels": valid_labels,
                    "matrix": cm.tolist()
                }
            },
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
    
    @staticmethod
    def evaluate_regression(response_list):
        """
        回归任务评估
        :param response_list: 响应列表
        :return: 评估报告字典
        """
        true_scores = []
        pred_scores = []
        text_list = []
        error_records = []
        
        for item in response_list:
            if item.get("status") == "failed":
                error_records.append(f"第{item.get('prompt_index', '?')}条：API调用失败")
                continue
            
            true_score = item.get("true_label")
            if true_score is None:
                error_records.append(f"第{item.get('prompt_index', '?')}条：缺少真实评分")
                continue
            
            try:
                true_score = float(true_score)
            except (ValueError, TypeError):
                error_records.append(f"第{item.get('prompt_index', '?')}条：无效真实评分")
                continue
            
            model_answer = item.get("model_answer")
            pred_score = EvaluationService.extract_numeric_score(model_answer)
            if pred_score is None:
                error_records.append(f"第{item.get('prompt_index', '?')}条：模型输出无有效评分")
                continue
            
            true_scores.append(true_score)
            pred_scores.append(pred_score)
            text_list.append(item.get("input_text", ""))
        
        if len(true_scores) == 0:
            return {
                "error": "无有效评估数据",
                "error_records": error_records
            }
        
        # 计算指标
        mae = mean_absolute_error(true_scores, pred_scores)
        mse = mean_squared_error(true_scores, pred_scores)
        rmse = np.sqrt(mse)
        r2 = r2_score(true_scores, pred_scores)
        
        return {
            "evaluation_summary": {
                "total_records": len(response_list),
                "invalid_records": len(error_records),
                "valid_evaluation_records": len(true_scores)
            },
            "metrics": {
                "mae": round(mae, 4),
                "mse": round(mse, 4),
                "rmse": round(rmse, 4),
                "r2_score": round(r2, 4)
            },
            "error_records": error_records,
            "sample_details": [
                {
                    "text": text_list[i],
                    "true_score": true_scores[i],
                    "pred_score": pred_scores[i],
                    "error": abs(true_scores[i] - pred_scores[i])
                } for i in range(len(true_scores))
            ]
        }
    
    @staticmethod
    def calc_bleu_4(reference: str, candidate: str) -> float:
        """计算BLEU-4分数"""
        if not reference or not candidate:
            return 0.0
        ref_tokens = list(reference.strip())
        cand_tokens = list(candidate.strip())
        smooth_fn = SmoothingFunction().method4
        return round(sentence_bleu([ref_tokens], cand_tokens, smoothing_function=smooth_fn), 4)
    
    @staticmethod
    def calc_lcs(reference: str, candidate: str) -> float:
        """计算LCS（最长公共子序列）"""
        if not reference or not candidate:
            return 0.0
        ref_len = len(reference)
        cand_len = len(candidate)
        dp = [[0]*(cand_len+1) for _ in range(ref_len+1)]
        for i in range(1, ref_len+1):
            for j in range(1, cand_len+1):
                if reference[i-1] == candidate[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        lcs_len = dp[ref_len][cand_len]
        return round(lcs_len / max(ref_len, cand_len), 4)
    
    @staticmethod
    def calc_rouge_l(reference: str, candidate: str) -> float:
        """计算ROUGE-L分数"""
        if not reference or not candidate:
            return 0.0
        try:
            rouge = Rouge()
            scores = rouge.get_scores(candidate, reference, avg=True)
            return round(scores['rouge-l']['f'], 4)
        except Exception:
            return 0.0
    
    @staticmethod
    def evaluate_continuous(response_list):
        """
        连续生成任务评估
        :param response_list: 响应列表
        :return: 评估报告字典
        """
        eval_data = []
        pass_at_k_count = 0
        total_valid = 0
        bleu_scores = []
        rouge_l_scores = []
        lcs_scores = []
        
        for item in response_list:
            prompt_idx = item.get("prompt_index", 0)
            input_text = item.get("input_text", "")
            true_response = item.get("true_response", "")
            model_answer = item.get("model_answer", "")
            status = item.get("status", "failed")
            
            bleu = 0.0
            rouge_l = 0.0
            lcs = 0.0
            is_qual = False
            
            if status == "success" and model_answer and true_response:
                total_valid += 1
                bleu = EvaluationService.calc_bleu_4(true_response, model_answer)
                rouge_l = EvaluationService.calc_rouge_l(true_response, model_answer)
                lcs = EvaluationService.calc_lcs(true_response, model_answer)
                
                bleu_scores.append(bleu)
                rouge_l_scores.append(rouge_l)
                lcs_scores.append(lcs)
                
                # 简单的合格判断（可以根据需求修改）
                is_qual = bleu > 0.3 or rouge_l > 0.3
                if is_qual:
                    pass_at_k_count += 1
            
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
        
        pass_at_k = round(pass_at_k_count / total_valid, 4) if total_valid > 0 else 0.0
        
        return {
            "evaluation_summary": {
                "total_samples": len(response_list),
                "valid_samples": total_valid,
                "qualified_samples": pass_at_k_count
            },
            "metrics": {
                "pass_at_k": pass_at_k,
                "average_bleu_4": round(np.mean(bleu_scores), 4) if bleu_scores else 0.0,
                "average_rouge_l": round(np.mean(rouge_l_scores), 4) if rouge_l_scores else 0.0,
                "average_lcs": round(np.mean(lcs_scores), 4) if lcs_scores else 0.0
            },
            "sample_details": eval_data
        }
