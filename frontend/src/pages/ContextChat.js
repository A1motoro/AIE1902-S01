import React, { useState } from 'react';
import apiService from '../services/api';

function ContextChat() {
  const [message, setMessage] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!message.trim()) {
      setError('请输入消息');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const result = await apiService.contextChat({
        session_id: sessionId,
        message: message.trim(),
        temperature: 0.7
      });

      if (result.status === 'success') {
        setSessionId(result.session_id);
        setHistory(result.history || []);
        setMessage('');
      } else {
        setError(result.error || '调用失败');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleNewSession = () => {
    setSessionId(null);
    setHistory([]);
    setMessage('');
    setError(null);
  };

  return (
    <div className="bg-white rounded-xl shadow-md p-8">
      <h1 className="text-3xl font-bold text-primary-600 border-b-4 border-primary-600 pb-3 mb-6">
        上下文对话
      </h1>
      <p className="text-gray-600 mb-8 leading-relaxed">
        支持多轮对话，系统会自动记住对话历史，保持上下文连贯性。
      </p>

      {sessionId && (
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4 bg-gray-50 p-4 rounded-lg">
          <span className="font-mono text-primary-600 font-semibold">
            会话ID: {sessionId.slice(0, 8)}...
          </span>
          <button 
            onClick={handleNewSession}
            className="px-6 py-2 bg-gray-200 text-gray-700 font-semibold rounded-lg hover:bg-gray-300 transition-colors"
          >
            新建会话
          </button>
        </div>
      )}

      <div className="bg-white rounded-xl border-2 border-gray-200 overflow-hidden">
        <div className="min-h-[400px] max-h-[500px] overflow-y-auto bg-gray-50 p-6">
          {history.length === 0 ? (
            <div className="flex items-center justify-center h-[400px] text-gray-400 text-lg">
              <p>暂无对话记录，开始对话吧！</p>
            </div>
          ) : (
            <div className="space-y-4">
              {history.map((msg, index) => (
                <div
                  key={index}
                  className={`animate-fadeIn ${
                    msg.role === 'user' ? 'ml-8' : 'mr-8'
                  }`}
                >
                  <div className="text-sm font-semibold text-gray-600 mb-2">
                    {msg.role === 'user' ? '👤 用户' : '🤖 助手'}
                  </div>
                  <div className={`p-4 rounded-lg leading-relaxed whitespace-pre-wrap ${
                    msg.role === 'user'
                      ? 'bg-gradient-to-r from-primary-600 to-secondary-600 text-white'
                      : 'bg-white border-2 border-gray-200 text-gray-800'
                  }`}>
                    {msg.content}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {error && (
          <div className="mx-6 my-4 bg-red-50 border-2 border-red-200 text-red-800 px-4 py-3 rounded-lg">
            <strong>错误：</strong> {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="p-6 bg-white border-t-2 border-gray-200 flex gap-4">
          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="输入您的消息..."
            rows="3"
            disabled={loading}
            onKeyPress={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(e);
              }
            }}
            className="flex-1 px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-600 focus:outline-none resize-none"
          />
          <button 
            type="submit" 
            disabled={loading}
            className="px-8 bg-gradient-to-r from-primary-600 to-secondary-600 text-white font-semibold rounded-lg hover:shadow-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? '发送中...' : '发送'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default ContextChat;
