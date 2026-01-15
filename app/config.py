"""
应用配置文件
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置类"""
    # Zhipu API配置
    ZHIPU_API_KEY = os.environ.get('ZHIPU_API_KEY', '7afd5e4b2d034c7bb78f52bcae10a3c4.JQH7MaLmRaVnCLD5')
    ZHIPU_API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    DEFAULT_MODEL = os.environ.get('DEFAULT_MODEL', 'glm-4')
    DEFAULT_TEMPERATURE = float(os.environ.get('DEFAULT_TEMPERATURE', '0.7'))
    DEFAULT_MAX_TOKENS = int(os.environ.get('DEFAULT_MAX_TOKENS', '1024'))
    MAX_DIALOG_ROUNDS = int(os.environ.get('MAX_DIALOG_ROUNDS', '10'))
    
    # 会话管理配置
    SESSION_TIMEOUT = int(os.environ.get('SESSION_TIMEOUT', '3600'))  # 1小时
    
    # 评估配置
    CLASSIFICATION_LABELS = ["积极", "消极", "中性"]
    REGRESSION_MIN_SCORE = 0
    REGRESSION_MAX_SCORE = 10
