import React from 'react';

const OverviewPage = () => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Welcome to Stock Dashboard</h2>
          <p className="text-gray-600 mb-4">
            A comprehensive platform for stock data exploration, technical analysis, and strategy backtesting.
          </p>
          <ul className="space-y-2 text-sm text-gray-600">
            <li>✓ Explore S&P 500 and STOXX 600 stocks</li>
            <li>✓ View detailed technical indicators</li>
            <li>✓ Calculate custom analyses</li>
            <li>✓ Test trading strategies</li>
            <li>✓ Compare multiple stocks</li>
          </ul>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Quick Start</h2>
          <ol className="space-y-3 text-sm text-gray-600">
            <li><strong>1. Explore Data:</strong> Go to Data Explorer to search and view stocks</li>
            <li><strong>2. Analyze:</strong> Use Analysis page to calculate technical indicators</li>
            <li><strong>3. Backtest:</strong> Test trading strategies with historical data</li>
            <li><strong>4. Compare:</strong> Compare performance across multiple stocks</li>
          </ol>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Available Features</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div>
            <h3 className="font-semibold text-blue-600 mb-2">📊 Data Exploration</h3>
            <p className="text-sm text-gray-600">
              Browse and filter stocks by index, sector, and fundamentals. View detailed price data and company metrics.
            </p>
          </div>
          <div>
            <h3 className="font-semibold text-green-600 mb-2">📈 Technical Analysis</h3>
            <p className="text-sm text-gray-600">
              Calculate RSI, MACD, Bollinger Bands, Moving Averages, and more. Customize analysis periods and indicators.
            </p>
          </div>
          <div>
            <h3 className="font-semibold text-purple-600 mb-2">🧪 Backtesting</h3>
            <p className="text-sm text-gray-600">
              Test trading strategies with historical data. Optimize parameters and measure performance metrics.
            </p>
          </div>
        </div>
      </div>

      <div className="bg-blue-50 border-l-4 border-blue-500 rounded-lg p-6">
        <h3 className="font-semibold text-blue-900 mb-2">💡 Tip</h3>
        <p className="text-sm text-blue-800">
          Start by exploring the data using the Data Explorer. Select stocks you're interested in, then use the Analysis page to understand their technical patterns. Finally, use the Backtesting tool to test your trading ideas.
        </p>
      </div>
    </div>
  );
};

export default OverviewPage;
