import React, { useState } from 'react';
import axios from 'axios';
import BacktestResults from '../components/BacktestResults';

const BacktestPage = () => {
  const [backtestConfig, setBacktestConfig] = useState({
    ticker: '',
    strategy_name: 'sma_crossover',
    strategy_params: {
      fast_period: 20,
      slow_period: 50,
    },
    start_date: new Date(Date.now() - 365 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end_date: new Date().toISOString().split('T')[0],
    initial_capital: 10000,
    position_size: 1.0,
    commission: 0.001,
  });

  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const API_URL = 'http://localhost:8000/api';

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setBacktestConfig({
      ...backtestConfig,
      [name]: value,
    });
  };

  const handleParamChange = (param, value) => {
    setBacktestConfig({
      ...backtestConfig,
      strategy_params: {
        ...backtestConfig.strategy_params,
        [param]: parseFloat(value),
      },
    });
  };

  const handleRunBacktest = async () => {
    if (!backtestConfig.ticker) {
      setError('Please select a stock');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const response = await axios.post(`${API_URL}/backtest/run`, backtestConfig);
      setResults(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error running backtest');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Configuration */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Backtest Configuration</h2>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Stock Ticker</label>
            <input
              type="text"
              name="ticker"
              placeholder="e.g., AAPL"
              value={backtestConfig.ticker}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md uppercase"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Strategy</label>
            <select
              name="strategy_name"
              value={backtestConfig.strategy_name}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            >
              <option value="sma_crossover">SMA Crossover</option>
              <option value="rsi">RSI</option>
              <option value="bollinger">Bollinger Bands</option>
              <option value="macd">MACD</option>
            </select>
          </div>
        </div>

        <div className="bg-gray-50 p-4 rounded mb-6">
          <h3 className="font-semibold mb-3">Strategy Parameters</h3>
          <div className="grid grid-cols-2 gap-4">
            {backtestConfig.strategy_name === 'sma_crossover' && (
              <>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Fast Period</label>
                  <input
                    type="number"
                    value={backtestConfig.strategy_params.fast_period}
                    onChange={(e) => handleParamChange('fast_period', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Slow Period</label>
                  <input
                    type="number"
                    value={backtestConfig.strategy_params.slow_period}
                    onChange={(e) => handleParamChange('slow_period', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  />
                </div>
              </>
            )}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
            <input
              type="date"
              name="start_date"
              value={backtestConfig.start_date}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">End Date</label>
            <input
              type="date"
              name="end_date"
              value={backtestConfig.end_date}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
        </div>

        <div className="grid grid-cols-3 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Initial Capital</label>
            <input
              type="number"
              name="initial_capital"
              value={backtestConfig.initial_capital}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Position Size</label>
            <input
              type="number"
              name="position_size"
              step="0.1"
              min="0"
              max="1"
              value={backtestConfig.position_size}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Commission</label>
            <input
              type="number"
              name="commission"
              step="0.001"
              value={backtestConfig.commission}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
        </div>

        <button
          onClick={handleRunBacktest}
          disabled={loading}
          className="w-full px-4 py-3 bg-blue-500 text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
        >
          {loading ? 'Running Backtest...' : 'Run Backtest'}
        </button>

        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded text-red-700">
            {error}
          </div>
        )}
      </div>

      {/* Results */}
      {results && <BacktestResults results={results} />}
    </div>
  );
};

export default BacktestPage;
