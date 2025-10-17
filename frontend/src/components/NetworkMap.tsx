import React, { useEffect, useRef, useState } from 'react';
import CytoscapeComponent from 'react-cytoscapejs';
import { NetworkNode, NetworkEdge } from '../types/network';
import { useNetworkStore } from '../stores/networkStore';

export const NetworkMap: React.FC = () => {
  const { topology, isLoading, fetchTopology } = useNetworkStore();
  const [selectedNamespace, setSelectedNamespace] = useState('default');
  const cyRef = useRef<cytoscape.Core | null>(null);

  useEffect(() => {
    fetchTopology(selectedNamespace);
  }, [selectedNamespace, fetchTopology]);

  const elements = React.useMemo(() => {
    if (!topology) return [];

    const nodes = topology.nodes.map((node: NetworkNode) => ({
      data: {
        id: node.id,
        label: node.name,
        type: node.type,
        status: node.status,
        namespace: node.namespace,
        ...node.metadata
      },
      classes: `${node.type} ${node.status}`
    }));

    const edges = topology.edges.map((edge: NetworkEdge) => ({
      data: {
        id: `${edge.source}-${edge.target}`,
        source: edge.source,
        target: edge.target,
        type: edge.type,
        status: edge.status,
        latency: edge.latency,
        ...edge.metadata
      },
      classes: `${edge.type} ${edge.status}`
    }));

    return [...nodes, ...edges];
  }, [topology]);

  const layout = {
    name: 'cose-bilkent',
    nodeDimensionsIncludeLabels: true,
    animate: true,
    animationDuration: 1000,
    fit: true,
    padding: 50
  };

  const stylesheet = [
    {
      selector: 'node',
      style: {
        'background-color': '#666',
        'label': 'data(label)',
        'text-valign': 'center',
        'text-halign': 'center',
        'font-size': '12px',
        'color': '#fff',
        'width': '60px',
        'height': '60px',
        'border-width': '2px',
        'border-color': '#fff'
      }
    },
    {
      selector: 'node.pod',
      style: {
        'background-color': '#4CAF50',
        'shape': 'round-rectangle'
      }
    },
    {
      selector: 'node.service',
      style: {
        'background-color': '#2196F3',
        'shape': 'diamond'
      }
    },
    {
      selector: 'node.node',
      style: {
        'background-color': '#FF9800',
        'shape': 'hexagon'
      }
    },
    {
      selector: 'node.unhealthy',
      style: {
        'background-color': '#F44336',
        'border-color': '#D32F2F',
        'border-width': '3px'
      }
    },
    {
      selector: 'edge',
      style: {
        'width': '2px',
        'line-color': '#666',
        'target-arrow-color': '#666',
        'target-arrow-shape': 'triangle',
        'curve-style': 'bezier'
      }
    },
    {
      selector: 'edge.blocked',
      style: {
        'line-color': '#F44336',
        'line-style': 'dashed',
        'target-arrow-color': '#F44336'
      }
    },
    {
      selector: 'edge.active',
      style: {
        'line-color': '#4CAF50',
        'line-width': '3px'
      }
    }
  ];

  const handleNodeClick = (event: any) => {
    const node = event.target;
    console.log('Node clicked:', node.data());
  };

  const handleEdgeClick = (event: any) => {
    const edge = event.target;
    console.log('Edge clicked:', edge.data());
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Network Topology</h1>
        <div className="flex space-x-4">
          <select
            value={selectedNamespace}
            onChange={(e) => setSelectedNamespace(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="default">default</option>
            <option value="kube-system">kube-system</option>
            <option value="production">production</option>
          </select>
          <button
            onClick={() => fetchTopology(selectedNamespace)}
            className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            Refresh
          </button>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="h-96 border border-gray-200 rounded-lg">
          <CytoscapeComponent
            elements={elements}
            style={{ width: '100%', height: '100%' }}
            layout={layout}
            stylesheet={stylesheet}
            cy={(cy) => {
              cyRef.current = cy;
              cy.on('tap', 'node', handleNodeClick);
              cy.on('tap', 'edge', handleEdgeClick);
            }}
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Legend</h3>
          <div className="space-y-2">
            <div className="flex items-center space-x-2">
              <div className="w-4 h-4 bg-green-500 rounded"></div>
              <span className="text-sm text-gray-600">Pod (Healthy)</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-4 h-4 bg-blue-500 rounded-full"></div>
              <span className="text-sm text-gray-600">Service</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-4 h-4 bg-orange-500 rounded"></div>
              <span className="text-sm text-gray-600">Node</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-4 h-4 bg-red-500 rounded"></div>
              <span className="text-sm text-gray-600">Unhealthy</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Statistics</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Total Nodes:</span>
              <span className="text-sm font-medium">{topology?.nodes.length || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Connections:</span>
              <span className="text-sm font-medium">{topology?.edges.length || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Healthy:</span>
              <span className="text-sm font-medium text-green-600">
                {topology?.nodes.filter(n => n.status === 'healthy').length || 0}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Issues:</span>
              <span className="text-sm font-medium text-red-600">
                {topology?.nodes.filter(n => n.status === 'unhealthy').length || 0}
              </span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="space-y-2">
            <button className="w-full px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500">
              Analyze Network
            </button>
            <button className="w-full px-4 py-2 bg-green-500 text-white rounded-md hover:bg-green-600 focus:outline-none focus:ring-2 focus:ring-green-500">
              AI Recommendations
            </button>
            <button className="w-full px-4 py-2 bg-purple-500 text-white rounded-md hover:bg-purple-600 focus:outline-none focus:ring-2 focus:ring-purple-500">
              Export Report
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
