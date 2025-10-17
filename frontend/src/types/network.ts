export interface NetworkNode {
  id: string;
  type: 'pod' | 'service' | 'node';
  name: string;
  namespace: string;
  status: 'healthy' | 'unhealthy' | 'unknown';
  metadata: Record<string, any>;
}

export interface NetworkEdge {
  source: string;
  target: string;
  type: 'connection' | 'blocked' | 'slow';
  latency?: number;
  status: 'active' | 'blocked' | 'error';
  metadata: Record<string, any>;
}

export interface NetworkTopology {
  nodes: NetworkNode[];
  edges: NetworkEdge[];
  namespace: string;
  generated_at: string;
}

export interface AnalysisResult {
  id: string;
  namespace: string;
  status: 'running' | 'completed' | 'failed';
  started_at: string;
  completed_at?: string;
  results?: {
    pods: any[];
    services: any[];
    connectivity: Record<string, any>;
    issues: Array<{
      type: string;
      severity: 'low' | 'medium' | 'high' | 'critical';
      description: string;
      affected_components: string[];
      recommendations: string[];
    }>;
  };
  errors?: string[];
}

export interface AIRecommendation {
  id: string;
  type: 'fix' | 'explanation' | 'suggestion';
  title: string;
  description: string;
  confidence: number;
  yaml_patch?: string;
  kubectl_command?: string;
}
