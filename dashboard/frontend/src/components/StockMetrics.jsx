import React from 'react';

const StockMetrics = ({ overview }) => {
  if (!overview) return null;

  const formatNumber = (num) => {
    if (!num) return 'N/A';
    if (num > 1e9) return `$${(num / 1e9).toFixed(2)}B`;
    if (num > 1e6) return `$${(num / 1e6).toFixed(2)}M`;
    return `$${num.toFixed(2)}`;
  };

  const changeColor = overview.change_percent >= 0 ? 'text-green-600' : 'text-red-600';

  return (
    <div className="grid grid-cols-4 gap-4 my-4">
      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">Current Price</p>
        <p className="text-2xl font-bold">${overview.price?.toFixed(2)}</p>
        <p className={`text-sm font-semibold ${changeColor}`}>
          {overview.change_percent >= 0 ? '+' : ''}{overview.change_percent?.toFixed(2)}%
        </p>
      </div>

      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">Market Cap</p>
        <p className="text-xl font-bold">{formatNumber(overview.fundamentals?.market_cap)}</p>
      </div>

      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">P/E Ratio</p>
        <p className="text-xl font-bold">{overview.fundamentals?.pe_ratio?.toFixed(2) || 'N/A'}</p>
      </div>

      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">Dividend Yield</p>
        <p className="text-xl font-bold">{overview.fundamentals?.dividend_yield?.toFixed(2) || 'N/A'}%</p>
      </div>

      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">52 Week High</p>
        <p className="text-xl font-bold">${overview.fundamentals?.fifty_two_week_high?.toFixed(2) || 'N/A'}</p>
      </div>

      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">52 Week Low</p>
        <p className="text-xl font-bold">${overview.fundamentals?.fifty_two_week_low?.toFixed(2) || 'N/A'}</p>
      </div>

      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">EPS</p>
        <p className="text-xl font-bold">${overview.fundamentals?.eps?.toFixed(2) || 'N/A'}</p>
      </div>

      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">ROE</p>
        <p className="text-xl font-bold">{overview.fundamentals?.roe?.toFixed(2) || 'N/A'}%</p>
      </div>
    </div>
  );
};

export default StockMetrics;
