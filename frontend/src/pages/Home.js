import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import apiService from '../services/api';

function Home() {
  const [healthStatus, setHealthStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkHealth();
  }, []);

  const checkHealth = async () => {
    try {
      const result = await apiService.healthCheck();
      setHealthStatus(result);
    } catch (error) {
      setHealthStatus({ status: 'error', message: error.message });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="bg-white rounded-xl shadow-md p-8 text-center">
        <h1 className="text-5xl font-bold bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent mb-4">
          欢迎使用 AIE1902
        </h1>
        <p className="text-2xl text-gray-600 mb-6">
          大模型API调用与评估系统
        </p>
        
        {loading ? (
          <div className="text-primary-600 text-lg">正在检查服务状态...</div>
        ) : (
          <div className={`inline-block px-6 py-3 rounded-full text-lg font-semibold ${
            healthStatus?.status === 'ok' 
              ? 'bg-green-100 text-green-800' 
              : 'bg-red-100 text-red-800'
          }`}>
            {healthStatus?.status === 'ok' ? '✅ 服务正常运行' : '❌ 服务异常'}
          </div>
        )}
      </div>

      {/* Features Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Link 
          to="/single" 
          className="bg-white rounded-xl shadow-md p-6 hover:shadow-xl hover:-translate-y-1 transition-all duration-200"
        >
          <div className="text-5xl mb-4">💬</div>
          <h3 className="text-xl font-bold text-primary-600 mb-2">单次对话</h3>
          <p className="text-gray-600">快速进行单次API调用，获取模型回复</p>
        </Link>

        <Link 
          to="/context" 
          className="bg-white rounded-xl shadow-md p-6 hover:shadow-xl hover:-translate-y-1 transition-all duration-200"
        >
          <div className="text-5xl mb-4">🔄</div>
          <h3 className="text-xl font-bold text-primary-600 mb-2">上下文对话</h3>
          <p className="text-gray-600">支持多轮对话，保持上下文连贯性</p>
        </Link>

        <Link 
          to="/batch" 
          className="bg-white rounded-xl shadow-md p-6 hover:shadow-xl hover:-translate-y-1 transition-all duration-200"
        >
          <div className="text-5xl mb-4">📦</div>
          <h3 className="text-xl font-bold text-primary-600 mb-2">批量调用</h3>
          <p className="text-gray-600">批量处理多个问题，提高效率</p>
        </Link>

        <Link 
          to="/evaluation" 
          className="bg-white rounded-xl shadow-md p-6 hover:shadow-xl hover:-translate-y-1 transition-all duration-200"
        >
          <div className="text-5xl mb-4">📊</div>
          <h3 className="text-xl font-bold text-primary-600 mb-2">评估功能</h3>
          <p className="text-gray-600">分类、回归、连续生成任务评估</p>
        </Link>
      </div>

      {/* Info Section */}
      <div className="bg-white rounded-xl shadow-md p-8">
        <h2 className="text-3xl font-bold text-primary-600 mb-6">功能特性</h2>
        <ul className="space-y-3">
          {[
            '✨ 支持单次和多轮对话',
            '🚀 批量API调用，高效处理',
            '📈 多种评估指标支持',
            '💾 会话历史管理',
            '🎯 智能prompt提取',
            '🔧 灵活的参数配置'
          ].map((feature, index) => (
            <li key={index} className="text-lg text-gray-700 py-2 border-b border-gray-100 last:border-0">
              {feature}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export default Home;
