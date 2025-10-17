# 🧠 K8s Network Debugger

> **AI-powered Kubernetes network troubleshooting and diagnostics tool**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-blue.svg)](https://reactjs.org/)

## 🎯 What is this?

K8s Network Debugger is a revolutionary tool for diagnosing network issues in Kubernetes clusters. The system uses **Local AI** for analysis without external APIs, extracting knowledge directly from your cluster.

### ✨ Key Features

- 🧠 **Local AI Engine** - intelligent analysis without external APIs
- ⚡ **Real-time Performance Testing** - ping, HTTP, DNS, bandwidth tests
- 🔍 **Knowledge Extraction** - extract insights from Kubernetes
- 🎨 **Modern Web UI** - React + TypeScript interface
- 💻 **Powerful CLI** - convenient command-line interface
- 🔒 **Secure** - all data stays within your cluster

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/your-org/k8s-network-debugger.git
cd k8s-network-debugger
```

### 2. Install dependencies
```bash
# Python dependencies
pip install -r requirements.txt

# Frontend dependencies
cd frontend && npm install && cd ..
```

### 3. Setup test cluster
```bash
# Create test cluster (Kind)
kind create cluster --name knd-test

# Deploy test applications
kubectl apply -f test-applications/
```

### 4. Run analysis
```bash
# CLI analysis
python3 cli.py analyze -n test-apps

# Web interface
make dev
```

## 📊 Demo

### CLI Analysis
```bash
$ python3 cli.py analyze -n test-apps

================================================================================
🧠 COMPREHENSIVE NETWORK ANALYSIS WITH LOCAL AI
================================================================================
📋 Namespace: test-apps
🎯 Health Score: 25/100
📊 Status: critical

📈 RESOURCE STATISTICS:
  • Total Pods: 4
  • Total Services: 4
  • NetworkPolicy: 2
  • Total Issues: 12

🤖 LOCAL AI ANALYSIS:
  • Status: critical
  • Health Score: 25/100

⚠️ ISSUES BY SEVERITY:
  🟠 High: 2
  🔴 Critical: 2
  🟡 Medium: 8

🔝 TOP-5 ISSUES:
  1. 🔴 DNS: CoreDNS missing in cluster
  2. 🟠 NetworkPolicy: NetworkPolicy 'deny-all' blocks all traffic
  3. 🟡 Port Conflict: Port 80 used in api-gateway and orders-service
  4. 🟠 Connectivity: Low connection success: 0.0% (0/9)
  5. 🟡 Service: Service kubernetes has no matching pods

⚡ PERFORMANCE TESTS:
  • Total Tests: 9
  • Successful: 0
  • Success Rate: 0.0%
================================================================================
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    K8s Network Debugger                        │
├─────────────────────────────────────────────────────────────────┤
│  🌐 Frontend (React + TypeScript)                              │
│  🔧 Backend (FastAPI + Python)                                 │
│  🧠 Local AI Engine (Rule Engine + Pattern Matcher)            │
│  ⚡ Performance Testing (Ping, HTTP, DNS, Bandwidth)           │
│  🔍 Knowledge Extraction (from K8s API)                        │
│  ☸️ Kubernetes Integration (kubectl + API)                     │
└─────────────────────────────────────────────────────────────────┘
```

Detailed architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

## 🛠️ Installation

### Requirements
- Python 3.8+
- Node.js 16+
- kubectl
- Docker (optional)
- Kubernetes cluster

### Development
```bash
# Clone
git clone https://github.com/your-org/k8s-network-debugger.git
cd k8s-network-debugger

# Python dependencies
pip install -r requirements.txt

# Frontend dependencies
cd frontend && npm install && cd ..

# Run in development mode
make dev
```

### Production
```bash
# Docker Compose
make deploy-docker

# Kubernetes
make deploy-k8s
```

## 📖 Usage

### CLI
```bash
# Analyze namespace
python3 cli.py analyze -n default

# Check connection
python3 cli.py check

# List pods
python3 cli.py pods -n test-apps

# List services
python3 cli.py services -n test-apps

# List NetworkPolicies
python3 cli.py policies -n test-apps
```

### Web Interface
```bash
# Start web server
make dev

# Open in browser
open http://localhost:3000
```

### API
```bash
# Comprehensive analysis
curl -X POST "http://localhost:8000/api/v1/analysis/comprehensive" \
  -H "Content-Type: application/json" \
  -d '{"namespace": "default"}'

# Health score
curl "http://localhost:8000/api/v1/analysis/health-score/default"

# Performance metrics
curl "http://localhost:8000/api/v1/analysis/performance/default"
```

## 🧠 Smart Rule Engine

**Rule-based network analysis with pattern matching** - no external APIs required:

### How it works?

1. **Knowledge Extraction** from Kubernetes API
2. **Pattern Analysis** in configuration
3. **Dynamic Rule Creation** based on found patterns
4. **Statistical Analysis** of performance
5. **Recommendation Generation** with confidence

> **Note**: This is a rule-based system with expert knowledge, not machine learning AI

### Analysis Examples

```python
# Extract knowledge from cluster
knowledge = knowledge_extractor.extract_cluster_knowledge("default")

# Create dynamic rules
if knowledge["network_patterns"]["blocking_patterns"]:
    create_deny_all_rule(pattern_name)

# AI analysis
ai_analysis = local_ai.analyze(cluster_data, performance_data, namespace)
```

## ⚡ Performance Testing

### Connectivity Tests
- **Ping Tests**: ICMP tests with RTT measurement
- **HTTP Tests**: HTTP requests with response time measurement
- **DNS Tests**: DNS resolution with timing
- **Bandwidth Tests**: throughput tests

### Metrics
- **Latency**: average, minimum, maximum latency
- **Packet Loss**: packet loss percentage
- **Success Rate**: successful connection percentage
- **Throughput**: bandwidth capacity

## 🔍 Knowledge Extraction

### What is extracted?
- **Network Patterns**: NetworkPolicy, Service, Pod patterns
- **Common Issues**: frequent problems from events and logs
- **Best Practices**: successful configurations
- **Resource Relationships**: connections between resources
- **Performance Baselines**: baseline performance metrics
- **Security Patterns**: security patterns

### Extracted Knowledge Examples
```json
{
  "network_patterns": {
    "network_policy_patterns": {
      "blocking_patterns": [
        {
          "policy_name": "deny-all",
          "type": "deny_all",
          "description": "Policy blocks all traffic"
        }
      ]
    },
    "service_patterns": {
      "common_ports": {
        "80": 2,
        "8080": 3
      }
    }
  }
}
```

## 🎨 Web Interface

### Components
- **Dashboard**: main overview panel
- **NetworkMap**: interactive network map
- **AIChat**: AI assistant chat
- **Analytics**: analytics and metrics

### Technologies
- **React 18**: modern UI framework
- **TypeScript**: typed JavaScript
- **Zustand**: state management
- **Cytoscape.js**: graph visualization
- **Chart.js**: charts and diagrams

## 🚀 Deployment

### Docker Compose
```yaml
version: '3.8'
services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - KND_ENV=production
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```

### Kubernetes
```bash
# Apply manifests
kubectl apply -f k8s/

# Check status
kubectl get pods -n knd-system

# Access service
kubectl port-forward svc/knd-backend 8000:8000 -n knd-system
```

## 🔧 Configuration

### Environment Variables
```bash
# Main settings
KND_ENV=development
KND_LOG_LEVEL=info

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Kubernetes
KUBECONFIG=/path/to/kubeconfig
```

### RBAC
```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: knd-backend
rules:
- apiGroups: [""]
  resources: ["pods", "services", "nodes", "namespaces"]
  verbs: ["get", "list", "watch"]
- apiGroups: ["networking.k8s.io"]
  resources: ["networkpolicies"]
  verbs: ["get", "list", "watch"]
```

## 📊 Monitoring

### Health Checks
- **API Health**: `/health`
- **K8s Connection**: `/api/v1/kubernetes/health`
- **AI Engine**: `/api/v1/ai/health`

### Metrics
- **Analysis Count**: number of analyses
- **Issue Detection Rate**: issue detection frequency
- **Performance Test Results**: test results

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Setup
```bash
# Install dependencies
make install

# Run tests
make test

# Check code
make lint

# Format code
make format
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Kubernetes](https://kubernetes.io/) - Container orchestration
- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [React](https://reactjs.org/) - UI library
- [Cytoscape.js](https://js.cytoscape.org/) - Graph visualization

## 📞 Support

- 📧 Email: support@k8s-network-debugger.com
- 💬 Discord: [Join our community](https://discord.gg/k8s-network-debugger)
- 📖 Documentation: [docs.k8s-network-debugger.com](https://docs.k8s-network-debugger.com)
- 🐛 Issues: [GitHub Issues](https://github.com/your-org/k8s-network-debugger/issues)

---

**Made with ❤️ for the Kubernetes community**