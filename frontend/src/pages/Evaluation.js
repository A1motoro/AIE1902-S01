import React, { useState } from 'react';
import apiService from '../services/api';
import { ClassificationCharts, RegressionCharts, ContinuousCharts } from '../components/Charts';

function Evaluation() {
  const [evalType, setEvalType] = useState('classification');
  const [dataInput, setDataInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!dataInput.trim()) {
      setError('请输入评估数据');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = JSON.parse(dataInput);
      
      let evalResult;
      if (evalType === 'classification') {
        evalResult = await apiService.evaluateClassification(data);
      } else if (evalType === 'regression') {
        evalResult = await apiService.evaluateRegression(data);
      } else if (evalType === 'continuous') {
        evalResult = await apiService.evaluateContinuous(data);
      }

      if (evalResult.status === 'success') {
        setResult(evalResult.report);
      } else {
        setError(evalResult.error || '评估失败');
      }
    } catch (err) {
      setError(`评估失败: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setDataInput('');
    setResult(null);
    setError(null);
  };

  const loadExample = () => {
    let example = '';
    if (evalType === 'classification') {
      example = JSON.stringify({
        response_list: [
          { prompt_index: 1, input_text: "今天天气真好", true_label: "积极", model_answer: "积极", status: "success" },
          { prompt_index: 2, input_text: "心情很糟糕", true_label: "消极", model_answer: "消极", status: "success" },
          { prompt_index: 3, input_text: "还行吧", true_label: "中性", model_answer: "中性", status: "success" }
        ],
        valid_labels: ["积极", "消极", "中性"]
      }, null, 2);
    } else if (evalType === 'regression') {
      example = JSON.stringify({
        response_list: [
          { prompt_index: 1, input_text: "评价文章1", true_label: 8.5, model_answer: "评分：8.2", status: "success" },
          { prompt_index: 2, input_text: "评价文章2", true_label: 6.0, model_answer: "评分：6.5", status: "success" }
        ]
      }, null, 2);
    } else if (evalType === 'continuous') {
      example = JSON.stringify({
        response_list: [
          { prompt_index: 1, input_text: "用户问题1", true_response: "这是参考回答", model_answer: "这是模型回答", status: "success" },
          { prompt_index: 2, input_text: "用户问题2", true_response: "另一个参考", model_answer: "另一个回答", status: "success" }
        ]
      }, null, 2);
    }
    setDataInput(example);
  };

  const exportResult = () => {
    if (!result) return;
    
    const dataStr = JSON.stringify(result, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `evaluation_result_${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-md p-8">
        <h1 className="text-3xl font-bold text-primary-600 border-b-4 border-primary-600 pb-3 mb-6">
          评估功能
        </h1>
        <p className="text-gray-600 mb-8 leading-relaxed">
          支持分类、回归、连续生成任务的评估，提供多种评估指标和可视化图表。
        </p>

        {/* 评估类型选择 */}
        <div className="bg-gray-50 p-6 rounded-lg mb-6">
          <label className="block text-sm font-semibold text-gray-700 mb-4">评估类型</label>
          <div className="flex flex-wrap gap-4">
            {[
              { value: 'classification', label: '分类评估' },
              { value: 'regression', label: '回归评估' },
              { value: 'continuous', label: '连续生成评估' }
            ].map(({ value, label }) => (
              <label key={value} className="flex items-center gap-2 cursor-pointer">
                <input
                  type="radio"
                  value={value}
                  checked={evalType === value}
                  onChange={(e) => setEvalType(e.target.value)}
                  disabled={loading}
                  className="w-5 h-5 text-primary-600 accent-primary-600"
                />
                <span className="text-gray-800 font-medium">{label}</span>
              </label>
            ))}
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <div className="flex items-center justify-between mb-2">
              <label htmlFor="dataInput" className="block text-sm font-semibold text-gray-700">
                评估数据（JSON格式）
              </label>
              <button
                type="button"
                onClick={loadExample}
                disabled={loading}
                className="text-primary-600 hover:text-primary-700 font-medium underline"
              >
                加载示例
              </button>
            </div>
            <textarea
              id="dataInput"
              value={dataInput}
              onChange={(e) => setDataInput(e.target.value)}
              placeholder="请输入JSON格式的评估数据，或点击"加载示例"查看格式"
              rows="12"
              disabled={loading}
              className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-600 focus:outline-none font-mono text-sm disabled:bg-gray-50"
            />
          </div>

          <div className="flex flex-wrap gap-4">
            <button 
              type="submit" 
              disabled={loading}
              className="px-8 py-3 bg-gradient-to-r from-primary-600 to-secondary-600 text-white font-semibold rounded-lg hover:shadow-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? '评估中...' : '开始评估'}
            </button>
            <button 
              type="button" 
              onClick={handleClear} 
              disabled={loading}
              className="px-8 py-3 bg-gray-200 text-gray-700 font-semibold rounded-lg hover:bg-gray-300 transition-colors"
            >
              清空
            </button>
            {result && (
              <button 
                type="button" 
                onClick={exportResult}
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
      </div>

      {result && (
        <div className="space-y-6">
          <div className="bg-white rounded-xl shadow-md p-8">
            <h3 className="text-2xl font-bold text-primary-600 border-b-4 border-primary-600 pb-3 mb-6">
              评估结果
            </h3>
            
            {/* 摘要信息 */}
            {result.evaluation_summary && (
              <div className="mb-8">
                <h4 className="text-xl font-bold text-gray-800 mb-4">摘要信息</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  {Object.entries(result.evaluation_summary).map(([key, value]) => (
                    <div key={key} className="bg-gray-50 p-4 rounded-lg">
                      <div className="text-gray-600 text-sm mb-1">{key}</div>
                      <div className="text-gray-900 font-bold text-lg">
                        {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 关键指标高亮 */}
            {evalType === 'classification' && result.metrics?.overall_accuracy && (
              <div className="mb-8 bg-gradient-to-r from-primary-600 to-secondary-600 text-white p-6 rounded-lg flex justify-between items-center">
                <span className="text-xl font-semibold">总体准确率</span>
                <strong className="text-4xl">{(result.metrics.overall_accuracy * 100).toFixed(2)}%</strong>
              </div>
            )}
          </div>

          {/* 可视化图表 */}
          {result.metrics && (
            <div>
              {evalType === 'classification' && (
                <ClassificationCharts metrics={result.metrics} />
              )}
              {evalType === 'regression' && (
                <RegressionCharts 
                  metrics={result.metrics} 
                  sampleDetails={result.sample_details}
                />
              )}
              {evalType === 'continuous' && (
                <ContinuousCharts 
                  metrics={result.metrics}
                  sampleDetails={result.sample_details}
                />
              )}
            </div>
          )}

          {/* 详细指标JSON */}
          <div className="bg-white rounded-xl shadow-md p-8">
            <h4 className="text-xl font-bold text-gray-800 mb-4">详细指标</h4>
            <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm border border-gray-200">
              {JSON.stringify(result.metrics, null, 2)}
            </pre>
          </div>

          {/* 错误记录 */}
          {result.error_records && result.error_records.length > 0 && (
            <div className="bg-white rounded-xl shadow-md p-8">
              <h4 className="text-xl font-bold text-red-600 mb-4">
                错误记录 ({result.error_records.length})
              </h4>
              <ul className="space-y-2">
                {result.error_records.map((err, index) => (
                  <li key={index} className="p-3 bg-red-50 border-l-4 border-red-500 text-red-800 rounded">
                    {err}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default Evaluation;
