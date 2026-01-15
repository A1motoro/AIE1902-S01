import React, { useState } from 'react';
import apiService from '../services/api';

function BatchCall() {
  const [prompts, setPrompts] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const promptCount = prompts.split('\n').filter(p => p.trim().length > 0).length;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!prompts.trim()) {
      setError('请输入问题列表');
      return;
    }

    const promptList = prompts
      .split('\n')
      .map(p => p.trim())
      .filter(p => p.length > 0);

    if (promptList.length === 0) {
      setError('请至少输入一个问题');
      return;
    }

    if (promptList.length > 100) {
      setError('最多支持100个问题');
      return;
    }

    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const result = await apiService.batchCall({
        prompts: promptList,
        temperature: 0.7,
        max_tokens: 512
      });

      if (result.status === 'success') {
        setResults(result);
      } else {
        setError(result.error || '批量调用失败');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setPrompts('');
    setResults(null);
    setError(null);
  };

  const exportResults = () => {
    if (!results) return;
    
    const dataStr = JSON.stringify(results.results, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `batch_results_${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white rounded-xl shadow-md p-8">
      <h1 className="text-3xl font-bold text-primary-600 border-b-4 border-primary-600 pb-3 mb-6">
        批量调用
      </h1>
      <p className="text-gray-600 mb-8 leading-relaxed">
        批量处理多个问题，每行一个问题，最多支持100个。
      </p>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label htmlFor="prompts" className="block text-sm font-semibold text-gray-700 mb-2">
            问题列表（每行一个问题）
          </label>
          <textarea
            id="prompts"
            value={prompts}
            onChange={(e) => setPrompts(e.target.value)}
            placeholder="什么是人工智能？&#10;什么是机器学习？&#10;什么是深度学习？"
            rows="10"
            disabled={loading}
            className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-600 focus:outline-none disabled:bg-gray-50"
          />
          <div className="mt-2 text-primary-600 font-semibold">
            已输入 {promptCount} 个问题
          </div>
        </div>

        <div className="flex flex-wrap gap-4">
          <button 
            type="submit" 
            disabled={loading}
            className="px-8 py-3 bg-gradient-to-r from-primary-600 to-secondary-600 text-white font-semibold rounded-lg hover:shadow-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? '处理中...' : '开始批量调用'}
          </button>
          <button 
            type="button" 
            onClick={handleClear} 
            disabled={loading}
            className="px-8 py-3 bg-gray-200 text-gray-700 font-semibold rounded-lg hover:bg-gray-300 transition-colors"
          >
            清空
          </button>
          {results && (
            <button 
              type="button" 
              onClick={exportResults}
              className="px-8 py-3 bg-gray-200 text-gray-700 font-semibold rounded-lg hover:bg-gray-300 transition-colors"
            >
              导出结果
            </button>
          )}
        </div>
      </form>

      {error && (
        <div className="mt-6 bg-red-50 border-2 border-red-200 text-red-800 px-4 py-3 rounded-lg">
          <strong>错误：</strong> {error}
        </div>
      )}

      {results && (
        <div className="mt-8 space-y-6">
          <div className="bg-gray-50 p-6 rounded-lg">
            <h3 className="text-xl font-bold text-primary-600 mb-4">处理结果</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-white p-4 rounded-lg text-center border-l-4 border-primary-600">
                <div className="text-gray-600 text-sm mb-1">总数</div>
                <div className="text-3xl font-bold text-gray-800">{results.total}</div>
              </div>
              <div className="bg-white p-4 rounded-lg text-center border-l-4 border-green-500">
                <div className="text-gray-600 text-sm mb-1">成功</div>
                <div className="text-3xl font-bold text-green-600">{results.success}</div>
              </div>
              <div className="bg-white p-4 rounded-lg text-center border-l-4 border-red-500">
                <div className="text-gray-600 text-sm mb-1">失败</div>
                <div className="text-3xl font-bold text-red-600">{results.failed}</div>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            {results.results.map((item, index) => (
              <div 
                key={index} 
                className={`p-6 rounded-lg shadow-sm border-l-4 ${
                  item.status === 'success' 
                    ? 'border-primary-600 bg-white' 
                    : 'border-red-500 bg-red-50'
                }`}
              >
                <div className="flex justify-between items-center mb-4">
                  <span className="font-bold text-primary-600 text-lg">
                    #{item.prompt_index}
                  </span>
                  <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                    item.status === 'success' 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {item.status === 'success' ? '✅ 成功' : '❌ 失败'}
                  </span>
                </div>
                <div className="mb-3 p-4 bg-gray-50 rounded-lg">
                  <strong className="text-gray-700">问题：</strong> 
                  <span className="text-gray-800 ml-2">
                    {item.core_prompt_used || item.prompt_item?.prompt || item.prompt_item}
                  </span>
                </div>
                {item.status === 'success' ? (
                  <div className="p-4 bg-blue-50 rounded-lg">
                    <strong className="text-gray-700">回答：</strong>
                    <div className="text-gray-800 mt-2 leading-relaxed whitespace-pre-wrap">
                      {item.model_answer}
                    </div>
                  </div>
                ) : (
                  <div className="p-4 bg-red-50 rounded-lg">
                    <strong className="text-red-700">错误：</strong>
                    <span className="text-red-600 ml-2">{item.error_msg || '未知错误'}</span>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default BatchCall;
