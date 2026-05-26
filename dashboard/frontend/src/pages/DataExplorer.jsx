import React, { useState, useEffect } from 'react';
import axios from 'axios';
import StockSelector from '../components/StockSelector';
import PriceChart from '../components/PriceChart';
import StockMetrics from '../components/StockMetrics';

const DataExplorer = () => {
  const [selectedStocks, setSelectedStocks] = useState([]);
  const [stockData, setStockData] = useState({});
  const [loading, setLoading] = useState(false);
  const [dateRange, setDateRange] = useState({
    start: new Date(Date.now() - 365 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end: new Date().toISOString().split('T')[0],
  });

  const API_URL = 'http://localhost:8000/api';

  const handleStockSelect = (stock) => {
    if (!selectedStocks.find(s => s.ticker === stock.ticker)) {
      setSelectedStocks([...selectedStocks, stock]);
    }
  };

  const handleStockRemove = (ticker) => {
    setSelectedStocks(selectedStocks.filter(s => s.ticker !== ticker));
    const newData = { ...stockData };
    delete newData[ticker];
    setStockData(newData);
  };

  const loadStockData = async (ticker) => {
    try {
      setLoading(true);
      const [overview, prices, technicals] = await Promise.all([
        axios.get(`${API_URL}/stocks/${ticker}/overview`),
        axios.get(`${API_URL}/stocks/${ticker}/prices`, {
          params: {
            start_date: dateRange.start,
            end_date: dateRange.end,
            limit: 500,
          },
        }),
        axios.get(`${API_URL}/stocks/${ticker}/technicals`, {
          params: {
            start_date: dateRange.start,
            end_date: dateRange.end,
            limit: 500,
          },
        }),
      ]);

      setStockData(prev => ({
        ...prev,
        [ticker]: {
          overview: overview.data,
          prices: prices.data.prices,
          technicals: technicals.data.technicals,
        },
      }));
    } catch (error) {
      console.error(`Error loading data for ${ticker}:`, error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    selectedStocks.forEach(stock => {
      if (!stockData[stock.ticker]) {
        loadStockData(stock.ticker);
      }
    });
  }, [selectedStocks, dateRange]);

  return (
    <div className="space-y-6">
      {/* Filter Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Stock Selection & Filters</h2>
        
        <div className="space-y-4">
          <StockSelector onSelect={handleStockSelect} />

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
              <input
                type="date"
                value={dateRange.start}
                onChange={(e) => setDateRange({ ...dateRange, start: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">End Date</label>
              <input
                type="date"
                value={dateRange.end}
                onChange={(e) => setDateRange({ ...dateRange, end: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              />
            </div>
          </div>
        </div>
      </div>

      {/* Selected Stocks */}
      {selectedStocks.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Selected Stocks ({selectedStocks.length})</h3>
          <div className="space-y-4">
            {selectedStocks.map(stock => (
              <div key={stock.ticker} className="border-l-4 border-blue-500 pl-4 py-3">
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <h4 className="font-semibold text-lg">{stock.ticker}</h4>
                    <p className="text-sm text-gray-600">{stock.name}</p>
                  </div>
                  <button
                    onClick={() => handleStockRemove(stock.ticker)}
                    className="px-3 py-1 bg-red-500 text-white rounded hover:bg-red-600"
                  >
                    Remove
                  </button>
                </div>

                {stockData[stock.ticker] && (
                  <>
                    <StockMetrics overview={stockData[stock.ticker].overview} />
                    <PriceChart
                      ticker={stock.ticker}
                      prices={stockData[stock.ticker].prices}
                      technicals={stockData[stock.ticker].technicals}
                    />
                  </>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {loading && (
        <div className="text-center py-8">
          <p className="text-gray-600">Loading data...</p>
        </div>
      )}
    </div>
  );
};

export default DataExplorer;
