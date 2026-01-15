import React, { useState } from 'react';
import apiService from '../services/api';

function SingleChat() {
  const [prompt, setPrompt] = useState('');
  const [temperature, setTemperature] = useState(0.7);
  const [maxTokens, setMaxTokens] = useState(1024);
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!prompt.trim()) {
      setError('请输入问题');
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const result = await apiService.singleChat({
        prompt: prompt.trim(),
        temperature: parseFloat(temperature),
        max_tokens: parseInt(maxTokens)
      });

      if (result.status === 'success') {
        setResponse(result.answer);
      } else {
        setError(result.error || '调用失败');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setPrompt('');
    setResponse(null);
    setError(null);
  };

  return (
    <div className="bg-white rounded-xl shadow-md p-8">
      <h1 className="text-3xl font-bold text-primary-600 border-b-4 border-primary-600 pb-3 mb-6">
        单次对话
      </h1>
      <p className="text-gray-600 mb-8 leading-relaxed">
        输入您的问题，获取大模型的单次回复。每次调用都是独立的，不保留上下文。
      </p>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label htmlFor="prompt" className="block text-sm font-semibold text-gray-700 mb-2">
            问题
          </label>
          <textarea
            id="prompt"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="请输入您的问题..."
            rows="6"
            disabled={loading}
            className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-600 focus:outline-none disabled:bg-gray-50 disabled:cursor-not-allowed"
          />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label htmlFor="temperature" className="block text-sm font-semibold text-gray-700 mb-2">
              Temperature: {temperature}
              <span className="text-sm font-normal text-gray-500"> (控制随机性，0-1之间)</span>
            </label>
            <input
              type="range"
              id="temperature"
              min="0"
              max="1"
              step="0.1"
              value={temperature}
              onChange={(e) => setTemperature(e.target.value)}
              disabled={loading}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-primary-600"
            />
          </div>

          <div>
            <label htmlFor="maxTokens" className="block text-sm font-semibold text-gray-700 mb-2">
              Max Tokens: {maxTokens}
              <span className="text-sm font-normal text-gray-500"> (最大输出长度)</span>
            </label>
            <input
              type="number"
              id="maxTokens"
              min="50"
              max="4096"
              step="50"
              value={maxTokens}
              onChange={(e) => setMaxTokens(e.target.value)}
              disabled={loading}
              className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:border-primary-600 focus:outline-none"
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-4">
          <button 
            type="submit" 
            disabled={loading}
            className="px-8 py-3 bg-gradient-to-r from-primary-600 to-secondary-600 text-white font-semibold rounded-lg hover:shadow-lg hover:-translate-y-0.5 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
          >
            {loading ? '处理中...' : '发送'}
          </button>
          <button 
            type="button" 
            onClick={handleClear} 
            disabled={loading}
            className="px-8 py-3 bg-gray-200 text-gray-700 font-semibold rounded-lg hover:bg-gray-300 transition-colors duration-200"
          >
            清空
          </button>
        </div>
      </form>

      {error && (
        <div className="mt-6 bg-red-50 border-2 border-red-200 text-red-800 px-4 py-3 rounded-lg">
          <strong>错误：</strong> {error}
        </div>
      )}

      {response && (
        <div className="mt-6 bg-gray-50 border-l-4 border-primary-600 rounded-lg p-6">
          <h3 className="text-xl font-bold text-primary-600 mb-4">模型回复</h3>
          <div className="bg-white p-6 rounded-lg shadow-sm whitespace-pre-wrap leading-relaxed">
            {response}
          </div>
        </div>
      )}
    </div>
  );
}

export default SingleChat;
