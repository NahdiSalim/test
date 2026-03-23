import { useState } from 'react';
import { Menu, X, MessageSquare, Activity, BarChart3, Info } from 'lucide-react';
import ChatbotPanel from './components/ChatbotPanel';
import DiagnosticPanel from './components/DiagnosticPanel';
import KPICharts from './components/KPICharts';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const tabs = [
    { id: 'dashboard', name: 'Dashboard', icon: Activity },
    { id: 'chatbot', name: 'AI Advisor', icon: MessageSquare },
    { id: 'diagnostics', name: 'Diagnostics', icon: BarChart3 },
  ];

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return (
          <div className="space-y-6">
            <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-6 rounded-lg shadow-xl">
              <h1 className="text-3xl font-bold text-white mb-2">
                QoS Buddy Dashboard
              </h1>
              <p className="text-blue-100">
                Multi-Agent Telecom Network Diagnostic System
              </p>
            </div>

            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <div className="xl:col-span-2">
                <KPICharts />
              </div>
              <div className="h-[600px]">
                <ChatbotPanel />
              </div>
              <div className="h-[600px]">
                <DiagnosticPanel />
              </div>
            </div>
          </div>
        );

      case 'chatbot':
        return (
          <div className="h-[calc(100vh-12rem)]">
            <ChatbotPanel />
          </div>
        );

      case 'diagnostics':
        return (
          <div className="space-y-6">
            <KPICharts />
            <DiagnosticPanel />
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-gray-900">
      {/* Top Navigation */}
      <nav className="bg-gray-800 border-b border-gray-700 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            {/* Logo */}
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">QoS Buddy</h1>
                <p className="text-xs text-gray-400">Multi-Agent System</p>
              </div>
            </div>

            {/* Desktop Navigation */}
            <div className="hidden md:flex items-center gap-2">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex items-center gap-2 px-4 py-2 rounded-lg transition ${
                      activeTab === tab.id
                        ? 'bg-blue-600 text-white'
                        : 'text-gray-300 hover:bg-gray-700'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{tab.name}</span>
                  </button>
                );
              })}
            </div>

            {/* Mobile Menu Button */}
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="md:hidden p-2 text-gray-400 hover:text-white"
            >
              {sidebarOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </nav>

      {/* Mobile Sidebar */}
      {sidebarOpen && (
        <div className="md:hidden fixed inset-0 z-40 bg-black/50" onClick={() => setSidebarOpen(false)}>
          <div
            className="absolute right-0 top-0 h-full w-64 bg-gray-800 shadow-xl p-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="space-y-2">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    onClick={() => {
                      setActiveTab(tab.id);
                      setSidebarOpen(false);
                    }}
                    className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition ${
                      activeTab === tab.id
                        ? 'bg-blue-600 text-white'
                        : 'text-gray-300 hover:bg-gray-700'
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                    <span>{tab.name}</span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {renderContent()}
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 border-t border-gray-700 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2 text-gray-400 text-sm">
              <Info className="w-4 h-4" />
              <span>Esprit School of Engineering - PIDEV 2025-2026</span>
            </div>
            <div className="flex items-center gap-4 text-gray-400 text-sm">
              <span>Team 4DS8</span>
              <span>•</span>
              <span>TDSP Methodology</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
