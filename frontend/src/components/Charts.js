import React from 'react';
import ReactECharts from 'echarts-for-react';

// 分类评估图表
export function ClassificationCharts({ metrics }) {
  if (!metrics) return null;

  // 准确率图表
  const accuracyOption = {
    title: {
      text: '总体准确率',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    series: [{
      type: 'gauge',
      progress: { show: true, width: 18 },
      axisLine: { lineStyle: { width: 18 } },
      axisTick: { show: false },
      splitLine: { length: 15, lineStyle: { width: 2, color: '#999' } },
      axisLabel: { distance: 25, color: '#999', fontSize: 12 },
      anchor: { show: true, showAbove: true, size: 25, itemStyle: { borderWidth: 10 } },
      detail: {
        valueAnimation: true,
        formatter: '{value}%',
        color: 'inherit',
        fontSize: 24,
        fontWeight: 'bold'
      },
      data: [{ value: (metrics.overall_accuracy * 100).toFixed(2), name: '准确率' }]
    }]
  };

  // 各类别指标对比图
  const labels = Object.keys(metrics.classification_report || {});
  const metricsCompareOption = {
    title: {
      text: '各类别指标对比',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['精确率', '召回率', 'F1分数'], bottom: 10 },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: { type: 'category', data: labels },
    yAxis: { type: 'value', max: 1, axisLabel: { formatter: '{value}' } },
    series: [
      {
        name: '精确率',
        type: 'bar',
        data: labels.map(label => metrics.classification_report[label]?.precision || 0),
        itemStyle: { color: '#667eea' }
      },
      {
        name: '召回率',
        type: 'bar',
        data: labels.map(label => metrics.classification_report[label]?.recall || 0),
        itemStyle: { color: '#764ba2' }
      },
      {
        name: 'F1分数',
        type: 'bar',
        data: labels.map(label => metrics.classification_report[label]?.f1_score || 0),
        itemStyle: { color: '#48bb78' }
      }
    ]
  };

  // 混淆矩阵热力图
  const confusionMatrix = metrics.confusion_matrix;
  const heatmapData = [];
  if (confusionMatrix && confusionMatrix.matrix) {
    confusionMatrix.matrix.forEach((row, i) => {
      row.forEach((value, j) => {
        heatmapData.push([j, i, value]);
      });
    });
  }

  const confusionMatrixOption = {
    title: {
      text: '混淆矩阵',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: {
      position: 'top',
      formatter: (params) => {
        const [x, y, value] = params.data;
        return `预测: ${confusionMatrix.labels[x]}<br/>真实: ${confusionMatrix.labels[y]}<br/>数量: ${value}`;
      }
    },
    grid: { height: '60%', top: '15%' },
    xAxis: {
      type: 'category',
      data: confusionMatrix?.labels || [],
      splitArea: { show: true },
      name: '预测标签',
      nameLocation: 'middle',
      nameGap: 30
    },
    yAxis: {
      type: 'category',
      data: confusionMatrix?.labels || [],
      splitArea: { show: true },
      name: '真实标签',
      nameLocation: 'middle',
      nameGap: 40
    },
    visualMap: {
      min: 0,
      max: Math.max(...heatmapData.map(d => d[2])),
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: '0%',
      inRange: { color: ['#f0f9ff', '#667eea'] }
    },
    series: [{
      type: 'heatmap',
      data: heatmapData,
      label: { show: true, fontSize: 14, fontWeight: 'bold' },
      emphasis: {
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0, 0, 0, 0.5)' }
      }
    }]
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded-lg shadow">
          <ReactECharts option={accuracyOption} style={{ height: '300px' }} />
        </div>
        <div className="bg-white p-4 rounded-lg shadow">
          <ReactECharts option={metricsCompareOption} style={{ height: '300px' }} />
        </div>
      </div>
      <div className="bg-white p-4 rounded-lg shadow">
        <ReactECharts option={confusionMatrixOption} style={{ height: '400px' }} />
      </div>
    </div>
  );
}

// 回归评估图表
export function RegressionCharts({ metrics, sampleDetails }) {
  if (!metrics) return null;

  // 指标卡片
  const metricsOption = {
    title: {
      text: '回归评估指标',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: { trigger: 'axis' },
    radar: {
      indicator: [
        { name: 'MAE', max: 1 },
        { name: 'RMSE', max: 1 },
        { name: 'R² Score', max: 1 }
      ],
      shape: 'circle',
      splitNumber: 5,
      name: { textStyle: { color: '#666' } },
      splitLine: { lineStyle: { color: '#ddd' } },
      splitArea: { show: true, areaStyle: { color: ['#fff', '#fafafa'] } },
      axisLine: { lineStyle: { color: '#ddd' } }
    },
    series: [{
      type: 'radar',
      data: [{
        value: [
          1 - (metrics.mae || 0),
          1 - (metrics.rmse || 0),
          metrics.r2_score || 0
        ],
        name: '评分',
        areaStyle: { color: 'rgba(102, 126, 234, 0.3)' },
        itemStyle: { color: '#667eea' }
      }]
    }]
  };

  // 预测vs真实散点图
  const scatterData = (sampleDetails || []).map((sample, index) => ({
    value: [sample.true_score, sample.pred_score],
    name: `样本${index + 1}`
  }));

  const scatterOption = {
    title: {
      text: '预测值 vs 真实值',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: {
      formatter: (params) => {
        const [trueVal, predVal] = params.value;
        return `真实值: ${trueVal}<br/>预测值: ${predVal}<br/>误差: ${Math.abs(trueVal - predVal).toFixed(2)}`;
      }
    },
    xAxis: { name: '真实值', nameLocation: 'middle', nameGap: 30 },
    yAxis: { name: '预测值', nameLocation: 'middle', nameGap: 40 },
    series: [
      {
        symbolSize: 10,
        data: scatterData,
        type: 'scatter',
        itemStyle: { color: '#667eea' }
      },
      {
        type: 'line',
        markLine: {
          symbol: 'none',
          lineStyle: { type: 'dashed', color: '#999' },
          data: [[{ coord: [0, 0] }, { coord: [10, 10] }]],
          label: { formatter: 'y=x' }
        }
      }
    ]
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded-lg shadow">
          <ReactECharts option={metricsOption} style={{ height: '350px' }} />
        </div>
        <div className="bg-white p-4 rounded-lg shadow">
          <ReactECharts option={scatterOption} style={{ height: '350px' }} />
        </div>
      </div>
    </div>
  );
}

// 连续生成评估图表
export function ContinuousCharts({ metrics, sampleDetails }) {
  if (!metrics) return null;

  // 指标对比柱状图
  const metricsBarOption = {
    title: {
      text: '生成质量指标',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    xAxis: {
      type: 'category',
      data: ['BLEU-4', 'ROUGE-L', 'LCS', 'Pass@K']
    },
    yAxis: { type: 'value', max: 1 },
    series: [{
      data: [
        { value: metrics.average_bleu_4 || 0, itemStyle: { color: '#667eea' } },
        { value: metrics.average_rouge_l || 0, itemStyle: { color: '#764ba2' } },
        { value: metrics.average_lcs || 0, itemStyle: { color: '#48bb78' } },
        { value: metrics.pass_at_k || 0, itemStyle: { color: '#f56565' } }
      ],
      type: 'bar',
      label: { show: true, position: 'top', formatter: '{c}' }
    }]
  };

  // 样本得分分布
  const scoreDistribution = (sampleDetails || []).map((sample, index) => ({
    name: `样本${sample.prompt_index}`,
    bleu: sample.bleu_4 || 0,
    rouge: sample.rouge_l || 0,
    lcs: sample.lcs || 0
  }));

  const distributionOption = {
    title: {
      text: '各样本得分分布',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: { trigger: 'axis' },
    legend: { data: ['BLEU-4', 'ROUGE-L', 'LCS'], bottom: 10 },
    xAxis: {
      type: 'category',
      data: scoreDistribution.map(d => d.name)
    },
    yAxis: { type: 'value', max: 1 },
    series: [
      {
        name: 'BLEU-4',
        type: 'line',
        data: scoreDistribution.map(d => d.bleu),
        smooth: true,
        itemStyle: { color: '#667eea' }
      },
      {
        name: 'ROUGE-L',
        type: 'line',
        data: scoreDistribution.map(d => d.rouge),
        smooth: true,
        itemStyle: { color: '#764ba2' }
      },
      {
        name: 'LCS',
        type: 'line',
        data: scoreDistribution.map(d => d.lcs),
        smooth: true,
        itemStyle: { color: '#48bb78' }
      }
    ]
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded-lg shadow">
          <ReactECharts option={metricsBarOption} style={{ height: '350px' }} />
        </div>
        <div className="bg-white p-4 rounded-lg shadow">
          <ReactECharts option={distributionOption} style={{ height: '350px' }} />
        </div>
      </div>
    </div>
  );
}
