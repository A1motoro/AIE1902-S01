"""
Flask应用初始化
"""
from flask import Flask
from flask_cors import CORS
import os

def create_app():
    """创建并配置Flask应用"""
    app = Flask(__name__)
    
    # 配置
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # 启用CORS（跨域支持）
    CORS(app)
    
    # 注册蓝图
    from app.routes import api_routes, eval_routes
    app.register_blueprint(api_routes.bp, url_prefix='/api')
    app.register_blueprint(eval_routes.bp, url_prefix='/api/eval')
    
    return app
