import React from 'react';
import { Activity, AlertTriangle, CheckCircle, XCircle, Network, Bot, BarChart3 } from 'lucide-react';

export const Dashboard: React.FC = () => {
  const stats = [
    { name: 'Total Pods', value: '24', icon: Activity, change: '+2', changeType: 'positive' },
    { name: 'Healthy Services', value: '18', icon: CheckCircle, change: '+1', changeType: 'positive' },
    { name: 'Network Issues', value: '3', icon: AlertTriangle, change: '-1', changeType: 'negative' },
    { name: 'Critical Alerts', value: '1', icon: XCircle, change: '0', changeType: 'neutral' },
  ];

  const recentAnalyses = [
    {
      id: '1',
      namespace: 'production',
      status: 'completed',
      issues: 2,
      timestamp: '2 minutes ago'
    },
    {
      id: '2', 
      namespace: 'staging',
      status: 'completed',
      issues: 0,
      timestamp: '15 minutes ago'
    },
    {
      id: '3',
      namespace: 'development',
      status: 'running',
      issues: null,
      timestamp: '1 hour ago'
    }
  ];

  const quickActions = [
    {
      title: 'Network Analysis',
      description: 'Analyze network connectivity and identify issues',
      icon: Network,
      color: 'blue',
      href: '/network'
    },
    {
      title: 'AI Assistant',
      description: 'Get AI-powered recommendations and fixes',
      icon: Bot,
      color: 'purple',
      href: '/ai'
    },
    {
      title: 'Analytics',
      description: 'View detailed network metrics and trends',
      icon: BarChart3,
      color: 'green',
      href: '/analytics'
    }
  ];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">K8s Network Debugger</h1>
        <p className="text-gray-600 mt-2">
          AI-powered network diagnostics for your Kubernetes cluster
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => (
          <div key={stat.name} className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <stat.icon className="h-8 w-8 text-gray-400" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">{stat.name}</p>
                <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
                <p className={`text-sm ${
                  stat.changeType === 'positive' ? 'text-green-600' :
                  stat.changeType === 'negative' ? 'text-red-600' :
                  'text-gray-500'
                }`}>
                  {stat.change} from last hour
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Recent Analyses */}
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-medium text-gray-900">Recent Analyses</h3>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              {recentAnalyses.map((analysis) => (
                <div key={analysis.id} className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className={`w-3 h-3 rounded-full ${
                      analysis.status === 'completed' ? 'bg-green-400' :
                      analysis.status === 'running' ? 'bg-yellow-400' :
                      'bg-red-400'
                    }`} />
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        {analysis.namespace} namespace
                      </p>
                      <p className="text-xs text-gray-500">{analysis.timestamp}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    {analysis.issues !== null ? (
                      <span className={`text-sm font-medium ${
                        analysis.issues === 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {analysis.issues} issues
                      </span>
                    ) : (
                      <span className="text-sm text-yellow-600">Running...</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-4">
              <button className="w-full px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500">
                View All Analyses
              </button>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-medium text-gray-900">Quick Actions</h3>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              {quickActions.map((action) => (
                <a
                  key={action.title}
                  href={action.href}
                  className="block p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  <div className="flex items-center space-x-3">
                    <div className={`p-2 rounded-lg bg-${action.color}-100`}>
                      <action.icon className={`h-6 w-6 text-${action.color}-600`} />
                    </div>
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">{action.title}</h4>
                      <p className="text-xs text-gray-500">{action.description}</p>
                    </div>
                  </div>
                </a>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* System Status */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">System Status</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-2">
                <CheckCircle className="h-6 w-6 text-green-600" />
              </div>
              <h4 className="text-sm font-medium text-gray-900">Backend API</h4>
              <p className="text-xs text-green-600">Healthy</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-2">
                <CheckCircle className="h-6 w-6 text-green-600" />
              </div>
              <h4 className="text-sm font-medium text-gray-900">Kubernetes</h4>
              <p className="text-xs text-green-600">Connected</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-yellow-100 rounded-full flex items-center justify-center mx-auto mb-2">
                <AlertTriangle className="h-6 w-6 text-yellow-600" />
              </div>
              <h4 className="text-sm font-medium text-gray-900">AI Engine</h4>
              <p className="text-xs text-yellow-600">Initializing</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
