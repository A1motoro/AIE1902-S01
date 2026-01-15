"""
Flask应用启动文件
"""
from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    # 从环境变量获取配置，默认值用于开发环境
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    print(f"🚀 Flask应用启动中...")
    print(f"📍 访问地址: http://{host}:{port}")
    print(f"🔧 调试模式: {debug}")
    print(f"📚 API文档:")
    print(f"   - 健康检查: GET /api/health")
    print(f"   - 单次调用: POST /api/chat/single")
    print(f"   - 上下文对话: POST /api/chat/context")
    print(f"   - 批量调用: POST /api/chat/batch")
    print(f"   - 分类评估: POST /api/eval/classification")
    print(f"   - 回归评估: POST /api/eval/regression")
    print(f"   - 连续生成评估: POST /api/eval/continuous")
    
    app.run(host=host, port=port, debug=debug)
