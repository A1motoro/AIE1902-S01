"""
评估相关路由
"""
from flask import Blueprint, request, jsonify
from app.services.eval_service import EvaluationService

bp = Blueprint('eval', __name__)

@bp.route('/classification', methods=['POST'])
def evaluate_classification():
    """
    分类任务评估
    请求体：
    {
        "response_list": [
            {
                "prompt_index": 1,
                "input_text": "...",
                "true_label": "积极",
                "model_answer": "...",
                "status": "success"
            },
            ...
        ],
        "valid_labels": ["积极", "消极", "中性"]  # 可选
    }
    """
    try:
        data = request.get_json()
        if not data or 'response_list' not in data:
            return jsonify({"error": "缺少response_list参数"}), 400
        
        response_list = data['response_list']
        valid_labels = data.get('valid_labels')
        
        if not isinstance(response_list, list):
            return jsonify({"error": "response_list必须是列表"}), 400
        
        result = EvaluationService.evaluate_classification(response_list, valid_labels)
        
        if "error" in result:
            return jsonify(result), 400
        
        return jsonify({
            "status": "success",
            "report": result
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/regression', methods=['POST'])
def evaluate_regression():
    """
    回归任务评估
    请求体：
    {
        "response_list": [
            {
                "prompt_index": 1,
                "input_text": "...",
                "true_label": 8.5,  # 真实评分
                "model_answer": "...",
                "status": "success"
            },
            ...
        ]
    }
    """
    try:
        data = request.get_json()
        if not data or 'response_list' not in data:
            return jsonify({"error": "缺少response_list参数"}), 400
        
        response_list = data['response_list']
        
        if not isinstance(response_list, list):
            return jsonify({"error": "response_list必须是列表"}), 400
        
        result = EvaluationService.evaluate_regression(response_list)
        
        if "error" in result:
            return jsonify(result), 400
        
        return jsonify({
            "status": "success",
            "report": result
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/continuous', methods=['POST'])
def evaluate_continuous():
    """
    连续生成任务评估
    请求体：
    {
        "response_list": [
            {
                "prompt_index": 1,
                "input_text": "...",
                "true_response": "参考回答",
                "model_answer": "模型回答",
                "status": "success"
            },
            ...
        ]
    }
    """
    try:
        data = request.get_json()
        if not data or 'response_list' not in data:
            return jsonify({"error": "缺少response_list参数"}), 400
        
        response_list = data['response_list']
        
        if not isinstance(response_list, list):
            return jsonify({"error": "response_list必须是列表"}), 400
        
        result = EvaluationService.evaluate_continuous(response_list)
        
        return jsonify({
            "status": "success",
            "report": result
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500
