import axios from 'axios';

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.error || error.message || '请求失败';
    return Promise.reject(new Error(message));
  }
);

// API服务
const apiService = {
  // 健康检查
  healthCheck: () => api.get('/health'),

  // 单次API调用
  singleChat: (data) => api.post('/chat/single', data),

  // 上下文对话
  contextChat: (data) => api.post('/chat/context', data),

  // 批量调用
  batchCall: (data) => api.post('/chat/batch', data),

  // 获取会话列表
  getSessions: () => api.get('/chat/sessions'),

  // 获取会话历史
  getSession: (sessionId) => api.get(`/chat/sessions/${sessionId}`),

  // 删除会话
  deleteSession: (sessionId) => api.delete(`/chat/sessions/${sessionId}`),

  // 清除会话历史
  clearSession: (sessionId) => api.post(`/chat/sessions/${sessionId}/clear`),

  // 分类评估
  evaluateClassification: (data) => api.post('/eval/classification', data),

  // 回归评估
  evaluateRegression: (data) => api.post('/eval/regression', data),

  // 连续生成评估
  evaluateContinuous: (data) => api.post('/eval/continuous', data),
};

export default apiService;
