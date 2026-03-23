import { useState, useEffect } from 'react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { Activity, TrendingUp, Radio } from 'lucide-react';
import { kpiAPI } from '../services/api';

export default function KPICharts() {
  const [kpiData, setKpiData] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchKPIs();
    const interval = setInterval(fetchKPIs, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchKPIs = async () => {
    try {
      const response = await kpiAPI.getRealtimeKPIs(50);
      setKpiData(response.kpis || []);
    } catch (error) {
      console.error('Error fetching KPIs:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const COLORS = {
    RSRP: '#3b82f6',
    SINR: '#22c55e',
    PRB: '#f97316',
    Throughput: '#a855f7',
    Latency: '#ef4444',
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400">
        Loading KPIs...
      </div>
    );
  }

  const recentData = kpiData.slice(-30);

  return (
    <div className="space-y-6">
      {/* Signal Quality Trends */}
      <div className="bg-gray-800 p-4 rounded-lg">
        <div className="flex items-center gap-2 mb-4">
          <Radio className="w-5 h-5 text-blue-400" />
          <h3 className="text-lg font-semibold text-white">
            Signal Quality (RSRP & SINR)
          </h3>
        </div>
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={recentData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis
              dataKey="timestamp"
              stroke="#9ca3af"
              tick={{ fill: '#9ca3af', fontSize: 12 }}
              tickFormatter={(value) => new Date(value).toLocaleTimeString()}
            />
            <YAxis stroke="#9ca3af" tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <Tooltip
              contentStyle={{
                backgroundColor: '#1f2937',
                border: '1px solid #374151',
                borderRadius: '8px',
              }}
              labelStyle={{ color: '#fff' }}
            />
            <Legend />
            <Line
              type="monotone"
              dataKey="RSRP"
              stroke={COLORS.RSRP}
              strokeWidth={2}
              dot={false}
              name="RSRP (dBm)"
            />
            <Line
              type="monotone"
              dataKey="SINR"
              stroke={COLORS.SINR}
              strokeWidth={2}
              dot={false}
              name="SINR (dB)"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Resource Utilization & Throughput */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-gray-800 p-4 rounded-lg">
          <div className="flex items-center gap-2 mb-4">
            <Activity className="w-5 h-5 text-orange-400" />
            <h3 className="text-lg font-semibold text-white">
              PRB Utilization (%)
            </h3>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={recentData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis
                dataKey="timestamp"
                stroke="#9ca3af"
                tick={{ fill: '#9ca3af', fontSize: 10 }}
                tickFormatter={(value) =>
                  new Date(value).toLocaleTimeString([], {
                    hour: '2-digit',
                    minute: '2-digit',
                  })
                }
              />
              <YAxis
                stroke="#9ca3af"
                tick={{ fill: '#9ca3af', fontSize: 12 }}
                domain={[0, 100]}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Legend />
              <Line
                type="monotone"
                dataKey="PRB_DL"
                stroke={COLORS.PRB}
                strokeWidth={2}
                dot={false}
                name="PRB DL"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-gray-800 p-4 rounded-lg">
          <div className="flex items-center gap-2 mb-4">
            <TrendingUp className="w-5 h-5 text-purple-400" />
            <h3 className="text-lg font-semibold text-white">
              Throughput (Mbps)
            </h3>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={recentData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis
                dataKey="timestamp"
                stroke="#9ca3af"
                tick={{ fill: '#9ca3af', fontSize: 10 }}
                tickFormatter={(value) =>
                  new Date(value).toLocaleTimeString([], {
                    hour: '2-digit',
                    minute: '2-digit',
                  })
                }
              />
              <YAxis stroke="#9ca3af" tick={{ fill: '#9ca3af', fontSize: 12 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Legend />
              <Line
                type="monotone"
                dataKey="throughput_DL"
                stroke={COLORS.Throughput}
                strokeWidth={2}
                dot={false}
                name="DL Throughput"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
