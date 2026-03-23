import { useState, useEffect } from 'react';
import { AlertTriangle, CheckCircle, XCircle, Clock, RefreshCw, Loader } from 'lucide-react';
import { diagnosticAPI } from '../services/api';

export default function DiagnosticPanel() {
  const [alerts, setAlerts] = useState([]);
  const [summary, setSummary] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(true);

  const fetchAlerts = async () => {
    setIsLoading(true);
    try {
      const [alertsData, summaryData] = await Promise.all([
        diagnosticAPI.getLatestAlerts(20),
        diagnosticAPI.getSummary(),
      ]);

      setAlerts(alertsData.alerts || []);
      setSummary(summaryData);
      setLastUpdate(new Date());
    } catch (error) {
      console.error('Error fetching alerts:', error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();

    if (autoRefresh) {
      const interval = setInterval(fetchAlerts, 30000);
      return () => clearInterval(interval);
    }
  }, [autoRefresh]);

  const getSeverityColor = (severity) => {
    const colors = {
      CRITICAL: 'bg-critical text-white',
      HIGH: 'bg-high text-white',
      MEDIUM: 'bg-medium text-gray-900',
      LOW: 'bg-low text-white',
      NONE: 'bg-normal text-white',
    };
    return colors[severity] || 'bg-gray-500 text-white';
  };

  const getSeverityIcon = (severity) => {
    if (severity === 'CRITICAL' || severity === 'HIGH') {
      return <XCircle className="w-5 h-5" />;
    }
    if (severity === 'MEDIUM') {
      return <AlertTriangle className="w-5 h-5" />;
    }
    return <CheckCircle className="w-5 h-5" />;
  };

  return (
    <div className="flex flex-col h-full bg-gray-800 rounded-lg shadow-xl">
      {/* Header */}
      <div className="bg-gradient-to-r from-red-600 to-orange-500 p-4 rounded-t-lg">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <AlertTriangle className="w-6 h-6 text-white" />
            <div>
              <h2 className="text-xl font-bold text-white">
                Agent 2: Diagnostic Monitor
              </h2>
              <p className="text-red-100 text-sm">Autonomous Network Analysis</p>
            </div>
          </div>
          <button
            onClick={fetchAlerts}
            disabled={isLoading}
            className="p-2 bg-white/20 hover:bg-white/30 rounded-lg transition"
            title="Refresh"
          >
            <RefreshCw
              className={`w-5 h-5 text-white ${isLoading ? 'animate-spin' : ''}`}
            />
          </button>
        </div>
      </div>

      {/* Summary Stats */}
      {summary && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 p-4 bg-gray-750">
          <div className="bg-gray-700 p-3 rounded-lg">
            <p className="text-gray-400 text-xs">Total Alerts</p>
            <p className="text-2xl font-bold text-white">{summary.total_alerts}</p>
          </div>
          <div className="bg-red-900/30 p-3 rounded-lg">
            <p className="text-red-300 text-xs">Critical</p>
            <p className="text-2xl font-bold text-red-400">{summary.critical}</p>
          </div>
          <div className="bg-orange-900/30 p-3 rounded-lg">
            <p className="text-orange-300 text-xs">High Priority</p>
            <p className="text-2xl font-bold text-orange-400">{summary.high}</p>
          </div>
          <div className="bg-green-900/30 p-3 rounded-lg">
            <p className="text-green-300 text-xs">Cells Monitored</p>
            <p className="text-2xl font-bold text-green-400">
              {summary.cells_monitored}
            </p>
          </div>
        </div>
      )}

      {/* Controls */}
      <div className="p-4 border-b border-gray-700 flex items-center justify-between">
        <div className="flex items-center gap-2 text-gray-400 text-sm">
          <Clock className="w-4 h-4" />
          <span>
            {lastUpdate
              ? `Updated ${lastUpdate.toLocaleTimeString()}`
              : 'Not updated'}
          </span>
        </div>
        <label className="flex items-center gap-2 text-gray-400 text-sm cursor-pointer">
          <input
            type="checkbox"
            checked={autoRefresh}
            onChange={(e) => setAutoRefresh(e.target.checked)}
            className="rounded"
          />
          Auto-refresh (30s)
        </label>
      </div>

      {/* Alerts List */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {isLoading && alerts.length === 0 ? (
          <div className="flex items-center justify-center h-full text-gray-400">
            <Loader className="w-6 h-6 animate-spin" />
          </div>
        ) : alerts.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <CheckCircle className="w-16 h-16 text-green-500 mb-4" />
            <p className="text-gray-300 text-lg font-semibold">
              All Systems Nominal
            </p>
            <p className="text-gray-500 text-sm">No issues detected</p>
          </div>
        ) : (
          alerts.map((alert, idx) => (
            <div
              key={idx}
              className="bg-gray-700 rounded-lg p-4 hover:bg-gray-650 transition"
            >
              {/* Alert Header */}
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center gap-2">
                  {getSeverityIcon(alert.severity)}
                  <span
                    className={`px-2 py-1 rounded text-xs font-bold ${getSeverityColor(
                      alert.severity
                    )}`}
                  >
                    {alert.severity}
                  </span>
                  <span className="text-white font-semibold">
                    {alert.issue_type}
                  </span>
                </div>
                <span className="text-gray-400 text-xs">{alert.cell_id}</span>
              </div>

              {/* KPIs */}
              <div className="flex flex-wrap gap-2 mb-3">
                {Object.entries(alert.kpis || {}).map(([key, value]) => (
                  <span
                    key={key}
                    className="text-xs bg-gray-600 px-2 py-1 rounded text-gray-300"
                  >
                    {key}: {typeof value === 'number' ? value.toFixed(1) : value}
                  </span>
                ))}
              </div>

              {/* Causes */}
              <div className="mb-3">
                <p className="text-gray-400 text-xs font-semibold mb-1">Causes:</p>
                <ul className="text-sm text-gray-300 space-y-1">
                  {alert.causes?.map((cause, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="text-orange-400 mt-1">•</span>
                      <span>{cause}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Recommendations */}
              <div>
                <p className="text-gray-400 text-xs font-semibold mb-1">
                  Recommendations:
                </p>
                <ul className="text-sm text-gray-300 space-y-1">
                  {alert.recommendations?.slice(0, 3).map((rec, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="text-green-400 mt-1">→</span>
                      <span>{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
