import React, { useState, useEffect } from 'react';
import axios from 'axios';

const ComparisonPage = () => {
  const [selectedTickers, setSelectedTickers] = useState([]);
  const [newTicker, setNewTicker] = useState('');
  const [comparisonData, setComparisonData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const API_URL = 'http://localhost:8000/api';

  const addTicker = () => {
    if (newTicker && !selectedTickers.includes(newTicker.toUpperCase())) {
      setSelectedTickers([...selectedTickers, newTicker.toUpperCase()]);
      setNewTicker('');
    }
  };

  const removeTicker = (ticker) => {
    setSelectedTickers(selectedTickers.filter(t => t !== ticker));
  };

  const handleCompare = async () => {
    if (selectedTickers.length < 2) {
      setError('Please select at least 2 stocks to compare');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const response = await axios.get(`${API_URL}/stocks/compare`, {
        params: { tickers: selectedTickers }
      });
      setComparisonData(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error comparing stocks');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Selection */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Compare Stocks</h2>

        <div className="flex gap-2 mb-4">
          <input
            type="text"
            placeholder="Enter ticker (e.g., AAPL)"
            value={newTicker}
            onChange={(e) => setNewTicker(e.target.value.toUpperCase())}
            onKeyPress={(e) => e.key === 'Enter' && addTicker()}
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md"
          />
          <button
            onClick={addTicker}
            className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
          >
            Add Stock
          </button>
        </div>

        {selectedTickers.length > 0 && (
          <div className="mb-4">
            <p className="text-sm text-gray-600 mb-2">Selected Stocks ({selectedTickers.length}):</p>
            <div className="flex flex-wrap gap-2">
              {selectedTickers.map(ticker => (
                <div
                  key={ticker}
                  className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full flex items-center gap-2"
                >
                  {ticker}
                  <button
                    onClick={() => removeTicker(ticker)}
                    className="font-bold hover:text-red-600"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        <button
          onClick={handleCompare}
          disabled={loading || selectedTickers.length < 2}
          className="w-full px-4 py-3 bg-green-500 text-white rounded-md hover:bg-green-600 disabled:opacity-50"
        >
          {loading ? 'Comparing...' : 'Compare Selected Stocks'}
        </button>

        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded text-red-700">
            {error}
          </div>
        )}
      </div>

      {/* Comparison Results */}
      {comparisonData && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-6">Comparison Results</h2>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            {Object.entries(comparisonData).map(([ticker, data]) => (
              <div key={ticker} className="border rounded-lg p-4">
                <h3 className="text-lg font-bold text-blue-600 mb-3">{ticker}</h3>
                <div className="space-y-2 text-sm">
                  <div>
                    <p className="text-gray-600">Price</p>
                    <p className="font-semibold">${data.price?.toFixed(2)}</p>
                  </div>
                  <div>
                    <p className="text-gray-600">Change</p>
                    <p className={`font-semibold ${data.change_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {data.change_percent?.toFixed(2)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-600">Market Cap</p>
                    <p className="font-semibold">
                      {data.fundamentals?.market_cap
                        ? `$${(data.fundamentals.market_cap / 1e9).toFixed(2)}B`
                        : 'N/A'}
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-600">P/E Ratio</p>
                    <p className="font-semibold">
                      {data.fundamentals?.pe_ratio?.toFixed(2) || 'N/A'}
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-600">Dividend Yield</p>
                    <p className="font-semibold">
                      {data.fundamentals?.dividend_yield?.toFixed(2) || 'N/A'}%
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-600">ROE</p>
                    <p className="font-semibold">
                      {data.fundamentals?.roe?.toFixed(2) || 'N/A'}%
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Comparison Table */}
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left">Metric</th>
                  {selectedTickers.map(ticker => (
                    <th key={ticker} className="px-4 py-2 text-center font-semibold">
                      {ticker}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr className="border-b">
                  <td className="px-4 py-2 font-semibold">Current Price</td>
                  {selectedTickers.map(ticker => (
                    <td key={ticker} className="px-4 py-2 text-center">
                      ${comparisonData[ticker]?.price?.toFixed(2)}
                    </td>
                  ))}
                </tr>
                <tr className="border-b">
                  <td className="px-4 py-2 font-semibold">Market Cap</td>
                  {selectedTickers.map(ticker => (
                    <td key={ticker} className="px-4 py-2 text-center">
                      ${(comparisonData[ticker]?.fundamentals?.market_cap / 1e9)?.toFixed(2) || 'N/A'}B
                    </td>
                  ))}
                </tr>
                <tr className="border-b">
                  <td className="px-4 py-2 font-semibold">P/E Ratio</td>
                  {selectedTickers.map(ticker => (
                    <td key={ticker} className="px-4 py-2 text-center">
                      {comparisonData[ticker]?.fundamentals?.pe_ratio?.toFixed(2) || 'N/A'}
                    </td>
                  ))}
                </tr>
                <tr className="border-b">
                  <td className="px-4 py-2 font-semibold">EPS</td>
                  {selectedTickers.map(ticker => (
                    <td key={ticker} className="px-4 py-2 text-center">
                      ${comparisonData[ticker]?.fundamentals?.eps?.toFixed(2) || 'N/A'}
                    </td>
                  ))}
                </tr>
                <tr className="border-b">
                  <td className="px-4 py-2 font-semibold">Dividend Yield</td>
                  {selectedTickers.map(ticker => (
                    <td key={ticker} className="px-4 py-2 text-center">
                      {comparisonData[ticker]?.fundamentals?.dividend_yield?.toFixed(2) || 'N/A'}%
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="px-4 py-2 font-semibold">ROE</td>
                  {selectedTickers.map(ticker => (
                    <td key={ticker} className="px-4 py-2 text-center">
                      {comparisonData[ticker]?.fundamentals?.roe?.toFixed(2) || 'N/A'}%
                    </td>
                  ))}
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default ComparisonPage;
