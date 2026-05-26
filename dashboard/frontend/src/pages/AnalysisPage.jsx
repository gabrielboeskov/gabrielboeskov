import React, { useState } from 'react';
import axios from 'axios';

const AnalysisPage = () => {
  const [analysisConfig, setAnalysisConfig] = useState({
    ticker: '',
    indicators: ['rsi', 'macd'],
    start_date: new Date(Date.now() - 365 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end_date: new Date().toISOString().split('T')[0],
  });

  const [analysisData, setAnalysisData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const API_URL = 'http://localhost:8000/api';

  const availableIndicators = [
    { value: 'rsi', label: 'RSI (Relative Strength Index)' },
    { value: 'macd', label: 'MACD (Moving Average Convergence Divergence)' },
    { value: 'bollinger', label: 'Bollinger Bands' },
    { value: 'sma', label: 'Simple Moving Averages' },
    { value: 'ema', label: 'Exponential Moving Averages' },
    { value: 'atr', label: 'ATR (Average True Range)' },
    { value: 'stochastic', label: 'Stochastic Oscillator' },
  ];

  const handleIndicatorToggle = (indicator) => {
    setAnalysisConfig(prev => ({
      ...prev,
      indicators: prev.indicators.includes(indicator)
        ? prev.indicators.filter(i => i !== indicator)
        : [...prev.indicators, indicator]
    }));
  };

  const handleAnalyze = async () => {
    if (!analysisConfig.ticker) {
      setError('Please enter a ticker symbol');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const response = await axios.post(`${API_URL}/analysis/calculate-indicators`, analysisConfig);
      setAnalysisData(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error calculating indicators');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Configuration */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Technical Analysis</h2>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Stock Ticker</label>
            <input
              type="text"
              placeholder="e.g., AAPL"
              value={analysisConfig.ticker}
              onChange={(e) => setAnalysisConfig({ ...analysisConfig, ticker: e.target.value.toUpperCase() })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Period</label>
            <select className="w-full px-3 py-2 border border-gray-300 rounded-md">
              <option>Last 1 Year</option>
              <option>Last 6 Months</option>
              <option>Last 3 Months</option>
              <option>Custom</option>
            </select>
          </div>
        </div>

        <div className="mb-6">
          <h3 className="font-semibold mb-3">Select Indicators</h3>
          <div className="grid grid-cols-2 gap-4">
            {availableIndicators.map(indicator => (
              <label key={indicator.value} className="flex items-center">
                <input
                  type="checkbox"
                  checked={analysisConfig.indicators.includes(indicator.value)}
                  onChange={() => handleIndicatorToggle(indicator.value)}
                  className="rounded border-gray-300"
                />
                <span className="ml-2">{indicator.label}</span>
              </label>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
            <input
              type="date"
              value={analysisConfig.start_date}
              onChange={(e) => setAnalysisConfig({ ...analysisConfig, start_date: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">End Date</label>
            <input
              type="date"
              value={analysisConfig.end_date}
              onChange={(e) => setAnalysisConfig({ ...analysisConfig, end_date: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
        </div>

        <button
          onClick={handleAnalyze}
          disabled={loading}
          className="w-full px-4 py-3 bg-blue-500 text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
        >
          {loading ? 'Analyzing...' : 'Calculate Indicators'}
        </button>

        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded text-red-700">
            {error}
          </div>
        )}
      </div>

      {/* Results */}
      {analysisData && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Analysis Results for {analysisData.ticker}</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left">Date</th>
                  {analysisData.data[0] && Object.keys(analysisData.data[0])
                    .filter(k => k !== 'date')
                    .map(key => <th key={key} className="px-4 py-2 text-right">{key}</th>)
                  }
                </tr>
              </thead>
              <tbody>
                {analysisData.data.slice(-30).map((row, idx) => (
                  <tr key={idx} className="border-b hover:bg-gray-50">
                    <td className="px-4 py-2">{row.date}</td>
                    {Object.entries(row)
                      .filter(([k]) => k !== 'date')
                      .map(([k, v]) => (
                        <td key={k} className="px-4 py-2 text-right">
                          {typeof v === 'number' ? v.toFixed(4) : v}
                        </td>
                      ))
                    }
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default AnalysisPage;
