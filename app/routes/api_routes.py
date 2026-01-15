"""
API调用相关路由
"""
from flask import Blueprint, request, jsonify
from app.services.zhipu_service import ZhipuService
from app.services.session_manager import session_manager

bp = Blueprint('api', __name__)

@bp.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({"status": "ok", "message": "API服务运行正常"})

@bp.route('/chat/single', methods=['POST'])
def single_chat():
    """
    单次API调用
    请求体：
    {
        "prompt": "用户输入的prompt",
        "api_key": "可选，API密钥",
        "model_name": "可选，模型名称",
        "temperature": 0.7,
        "max_tokens": 1024
    }
    """
    try:
        data = request.get_json()
        if not data or 'prompt' not in data:
            return jsonify({"error": "缺少prompt参数"}), 400
        
        prompt = data['prompt']
        api_key = data.get('api_key')
        model_name = data.get('model_name')
        temperature = data.get('temperature')
        max_tokens = data.get('max_tokens')
        
        answer, full_response = ZhipuService.single_call(
            prompt, api_key, model_name, temperature, max_tokens
        )
        
        if answer is None:
            return jsonify({
                "status": "failed",
                "error": str(full_response)
            }), 500
        
        return jsonify({
            "status": "success",
            "answer": answer,
            "full_response": full_response
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/chat/context', methods=['POST'])
def context_chat():
    """
    带上下文的对话API调用
    请求体：
    {
        "session_id": "会话ID（可选，不提供则创建新会话）",
        "message": "当前用户消息",
        "api_key": "可选",
        "model_name": "可选",
        "temperature": 0.7,
        "max_tokens": 1024
    }
    """
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({"error": "缺少message参数"}), 400
        
        session_id = data.get('session_id')
        message = data['message']
        
        # 如果没有session_id，创建新会话
        if not session_id:
            session_id = session_manager.create_session()
        
        # 获取对话历史
        history = session_manager.get_history(session_id)
        
        # 添加用户消息到历史
        session_manager.add_message(session_id, "user", message)
        
        # 调用API（使用完整历史）
        updated_history = session_manager.get_history(session_id)
        answer, full_response = ZhipuService.single_call(
            updated_history,
            data.get('api_key'),
            data.get('model_name'),
            data.get('temperature'),
            data.get('max_tokens')
        )
        
        if answer is None:
            return jsonify({
                "status": "failed",
                "session_id": session_id,
                "error": str(full_response)
            }), 500
        
        # 添加助手回复到历史
        session_manager.add_message(session_id, "assistant", answer)
        
        return jsonify({
            "status": "success",
            "session_id": session_id,
            "answer": answer,
            "history": session_manager.get_history(session_id)
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/chat/batch', methods=['POST'])
def batch_chat():
    """
    批量API调用
    请求体：
    {
        "prompts": [
            {"prompt": "..."} 或 "简单字符串",
            ...
        ],
        "api_key": "可选",
        "model_name": "可选",
        "temperature": 0.7,
        "max_tokens": 1024
    }
    """
    try:
        data = request.get_json()
        if not data or 'prompts' not in data:
            return jsonify({"error": "缺少prompts参数"}), 400
        
        prompts = data['prompts']
        if not isinstance(prompts, list) or len(prompts) == 0:
            return jsonify({"error": "prompts必须是非空列表"}), 400
        
        # 限制批量大小
        if len(prompts) > 100:
            return jsonify({"error": "批量调用最多支持100个prompt"}), 400
        
        batch_response = ZhipuService.batch_call(
            prompts,
            data.get('api_key'),
            data.get('model_name'),
            data.get('temperature'),
            data.get('max_tokens')
        )
        
        success_count = len([r for r in batch_response if r.get("status") == "success"])
        
        return jsonify({
            "status": "success",
            "total": len(batch_response),
            "success": success_count,
            "failed": len(batch_response) - success_count,
            "results": batch_response
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/chat/sessions', methods=['GET'])
def list_sessions():
    """获取所有会话列表"""
    try:
        sessions = session_manager.get_all_sessions()
        return jsonify({
            "status": "success",
            "sessions": sessions,
            "count": len(sessions)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/chat/sessions/<session_id>', methods=['GET'])
def get_session(session_id):
    """获取指定会话的历史"""
    try:
        history = session_manager.get_history(session_id)
        return jsonify({
            "status": "success",
            "session_id": session_id,
            "history": history,
            "message_count": len(history)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/chat/sessions/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    """删除会话"""
    try:
        session_manager.delete_session(session_id)
        return jsonify({
            "status": "success",
            "message": f"会话 {session_id} 已删除"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/chat/sessions/<session_id>/clear', methods=['POST'])
def clear_session(session_id):
    """清除会话历史"""
    try:
        session_manager.clear_session(session_id)
        return jsonify({
            "status": "success",
            "message": f"会话 {session_id} 历史已清除"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
