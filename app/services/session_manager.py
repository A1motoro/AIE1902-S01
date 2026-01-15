"""
会话管理服务
管理多用户的对话历史
"""
import uuid
import time
from typing import Dict, List
from app.config import Config

class SessionManager:
    """会话管理器"""
    
    def __init__(self):
        # 存储会话：{session_id: {"history": [...], "created_at": timestamp, "last_access": timestamp}}
        self.sessions: Dict[str, Dict] = {}
    
    def create_session(self) -> str:
        """
        创建新会话
        :return: 会话ID
        """
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "history": [],
            "created_at": time.time(),
            "last_access": time.time()
        }
        return session_id
    
    def get_history(self, session_id: str) -> List[Dict]:
        """
        获取会话历史
        :param session_id: 会话ID
        :return: 对话历史列表
        """
        if session_id not in self.sessions:
            return []
        
        self.sessions[session_id]["last_access"] = time.time()
        return self.sessions[session_id]["history"]
    
    def add_message(self, session_id: str, role: str, content: str):
        """
        添加消息到会话历史
        :param session_id: 会话ID
        :param role: 角色（user/assistant）
        :param content: 消息内容
        """
        if session_id not in self.sessions:
            return
        
        self.sessions[session_id]["history"].append({
            "role": role,
            "content": content
        })
        self.sessions[session_id]["last_access"] = time.time()
        
        # 限制历史长度
        max_rounds = Config.MAX_DIALOG_ROUNDS
        history = self.sessions[session_id]["history"]
        if len(history) > max_rounds * 2:
            self.sessions[session_id]["history"] = history[-max_rounds*2:]
    
    def clear_session(self, session_id: str):
        """
        清除会话历史
        :param session_id: 会话ID
        """
        if session_id in self.sessions:
            self.sessions[session_id]["history"] = []
            self.sessions[session_id]["last_access"] = time.time()
    
    def delete_session(self, session_id: str):
        """
        删除会话
        :param session_id: 会话ID
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
    
    def cleanup_expired_sessions(self):
        """
        清理过期会话
        """
        current_time = time.time()
        expired_sessions = [
            sid for sid, session in self.sessions.items()
            if current_time - session["last_access"] > Config.SESSION_TIMEOUT
        ]
        for sid in expired_sessions:
            del self.sessions[sid]
    
    def get_all_sessions(self) -> List[Dict]:
        """
        获取所有会话信息（用于调试）
        :return: 会话列表
        """
        return [
            {
                "session_id": sid,
                "message_count": len(session["history"]),
                "created_at": session["created_at"],
                "last_access": session["last_access"]
            }
            for sid, session in self.sessions.items()
        ]

# 全局会话管理器实例
session_manager = SessionManager()
