# ⚖️ Load Balancer Testing Guide

## 🎯 Типы балансировщиков в Kubernetes

### **1. 🌐 Service Load Balancing**
- **ClusterIP** - внутренний балансировщик
- **NodePort** - порт на каждом узле
- **LoadBalancer** - внешний балансировщик
- **ExternalName** - внешний DNS

### **2. 🚪 Ingress Load Balancing**
- **Ingress Controller** - NGINX, Traefik, HAProxy
- **Path-based routing** - маршрутизация по пути
- **Host-based routing** - маршрутизация по хосту
- **SSL termination** - завершение SSL

### **3. 🔄 Application Load Balancing**
- **Pod-to-Pod** - балансировка между подами
- **Service-to-Service** - балансировка между сервисами
- **Cross-namespace** - балансировка между namespace

## 🛠️ Методы тестирования балансировщиков

### **1. 📊 Service Load Balancing Tests**

#### **A. ClusterIP Service Testing:**
```bash
# Получаем ClusterIP сервиса
kubectl get service api-gateway -n test-apps -o jsonpath='{.spec.clusterIP}'

# Тестируем доступность
kubectl exec pod-name -- curl http://api-gateway.test-apps.svc.cluster.local:80

# Тестируем балансировку между подами
for i in {1..10}; do
  kubectl exec pod-name -- curl -s http://api-gateway:80/health
done
```

#### **B. NodePort Service Testing:**
```bash
# Получаем NodePort
kubectl get service api-gateway -n test-apps -o jsonpath='{.spec.ports[0].nodePort}'

# Тестируем через NodePort
curl http://node-ip:node-port/health

# Тестируем с разных узлов
kubectl get nodes -o wide
for node in $(kubectl get nodes -o jsonpath='{.items[*].status.addresses[?(@.type=="InternalIP")].address}'); do
  curl http://$node:node-port/health
done
```

#### **C. LoadBalancer Service Testing:**
```bash
# Получаем External IP
kubectl get service api-gateway -n test-apps -o jsonpath='{.status.loadBalancer.ingress[0].ip}'

# Тестируем внешний доступ
curl http://external-ip:80/health

# Тестируем с разных источников
curl -H "X-Forwarded-For: 1.2.3.4" http://external-ip:80/health
```

### **2. 🚪 Ingress Load Balancing Tests**

#### **A. Ingress Controller Testing:**
```bash
# Проверяем Ingress Controller
kubectl get pods -n ingress-nginx

# Тестируем Ingress
curl -H "Host: api.example.com" http://ingress-ip/health

# Тестируем SSL
curl -k https://api.example.com/health
```

#### **B. Path-based Routing:**
```bash
# Тестируем разные пути
curl http://ingress-ip/api/v1/health
curl http://ingress-ip/api/v2/health
curl http://ingress-ip/admin/health
```

#### **C. Host-based Routing:**
```bash
# Тестируем разные хосты
curl -H "Host: api.example.com" http://ingress-ip/health
curl -H "Host: admin.example.com" http://ingress-ip/health
curl -H "Host: www.example.com" http://ingress-ip/health
```

### **3. 🔄 Application Load Balancing Tests**

#### **A. Pod-to-Pod Load Balancing:**
```bash
# Тестируем балансировку между подами
for i in {1..20}; do
  kubectl exec source-pod -- curl -s http://target-service:80/health
  echo "Request $i completed"
done
```

#### **B. Service-to-Service Load Balancing:**
```bash
# Тестируем цепочку сервисов
kubectl exec api-gateway -- curl http://orders-service:80/health
kubectl exec orders-service -- curl http://payment-service:80/health
kubectl exec payment-service -- curl http://user-service:80/health
```

## 🧪 **Практические тесты балансировщиков**

### **1. 📊 Health Check Testing**

#### **A. Endpoint Health Checks:**
```bash
# Получаем endpoints
kubectl get endpoints api-gateway -n test-apps

# Тестируем каждый endpoint
kubectl get endpoints api-gateway -n test-apps -o jsonpath='{.subsets[0].addresses[*].ip}' | tr ' ' '\n' | while read ip; do
  kubectl exec test-pod -- curl http://$ip:80/health
done
```

#### **B. Service Health Checks:**
```bash
# Тестируем readiness probe
kubectl get pods -l app=api-gateway -o jsonpath='{.items[*].status.conditions[?(@.type=="Ready")].status}'

# Тестируем liveness probe
kubectl get pods -l app=api-gateway -o jsonpath='{.items[*].status.conditions[?(@.type=="Ready")].status}'
```

### **2. ⚡ Performance Testing**

#### **A. Load Testing:**
```bash
# Простой load test
for i in {1..100}; do
  kubectl exec test-pod -- curl -s http://api-gateway:80/health &
done
wait
```

#### **B. Stress Testing:**
```bash
# Stress test с измерением времени
time for i in {1..1000}; do
  kubectl exec test-pod -- curl -s http://api-gateway:80/health > /dev/null
done
```

### **3. 🔍 Troubleshooting Load Balancer Issues**

#### **A. Service Discovery Issues:**
```bash
# Проверяем DNS разрешение
kubectl exec test-pod -- nslookup api-gateway
kubectl exec test-pod -- nslookup api-gateway.test-apps.svc.cluster.local

# Проверяем DNS конфигурацию
kubectl exec test-pod -- cat /etc/resolv.conf
```

#### **B. Network Policy Issues:**
```bash
# Проверяем NetworkPolicy
kubectl get networkpolicies -n test-apps

# Тестируем с разных подов
kubectl exec pod-1 -- curl http://api-gateway:80/health
kubectl exec pod-2 -- curl http://api-gateway:80/health
```

#### **C. Resource Exhaustion:**
```bash
# Проверяем ресурсы подов
kubectl top pods -n test-apps

# Проверяем ресурсы узлов
kubectl top nodes

# Проверяем лимиты
kubectl describe pod api-gateway-xxx -n test-apps
```

## 🎯 **Автоматизированное тестирование балансировщиков**

### **1. 🔧 Load Balancer Test Suite**

```python
class LoadBalancerTester:
    def __init__(self):
        self.k8s_service = KubernetesService()
        self.performance_tester = PerformanceTester()
    
    def test_service_load_balancing(self, service_name: str, namespace: str):
        """Тестируем балансировку сервиса"""
        results = {
            "service_name": service_name,
            "namespace": namespace,
            "tests": []
        }
        
        # 1. Получаем endpoints
        endpoints = self.k8s_service.get_endpoints(namespace)
        service_endpoints = [ep for ep in endpoints if ep["name"] == service_name]
        
        if not service_endpoints:
            return {"error": "No endpoints found"}
        
        # 2. Тестируем каждый endpoint
        for endpoint in service_endpoints[0].get("subsets", []):
            for address in endpoint.get("addresses", []):
                ip = address["ip"]
                test_result = self._test_endpoint(ip, service_name, namespace)
                results["tests"].append(test_result)
        
        # 3. Тестируем балансировку
        balance_result = self._test_load_balancing(service_name, namespace)
        results["load_balancing"] = balance_result
        
        return results
    
    def _test_endpoint(self, ip: str, service_name: str, namespace: str):
        """Тестируем конкретный endpoint"""
        # Ping тест
        ping_result = self.performance_tester.ping_test("test-pod", ip, namespace)
        
        # HTTP тест
        http_result = self.performance_tester.http_latency_test("test-pod", ip, namespace)
        
        return {
            "endpoint_ip": ip,
            "ping": ping_result,
            "http": http_result,
            "overall_status": "SUCCESS" if ping_result["status"] == "SUCCESS" and http_result["status"] == "SUCCESS" else "FAILED"
        }
    
    def _test_load_balancing(self, service_name: str, namespace: str):
        """Тестируем балансировку нагрузки"""
        # Выполняем множественные запросы
        requests = []
        for i in range(20):
            result = self.performance_tester.http_latency_test("test-pod", service_name, namespace)
            requests.append(result)
        
        # Анализируем распределение
        successful_requests = [r for r in requests if r["status"] == "SUCCESS"]
        success_rate = len(successful_requests) / len(requests)
        
        # Измеряем латентность
        latencies = [r["latency_ms"] for r in successful_requests if r.get("latency_ms")]
        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        
        return {
            "total_requests": len(requests),
            "successful_requests": len(successful_requests),
            "success_rate": success_rate,
            "average_latency_ms": avg_latency,
            "min_latency_ms": min(latencies) if latencies else 0,
            "max_latency_ms": max(latencies) if latencies else 0
        }
```

### **2. 🚪 Ingress Load Balancer Testing**

```python
def test_ingress_load_balancing(self, ingress_name: str, namespace: str):
    """Тестируем балансировку Ingress"""
    results = {
        "ingress_name": ingress_name,
        "namespace": namespace,
        "tests": []
    }
    
    # 1. Получаем Ingress
    ingress = self.k8s_service.get_ingress(namespace)
    target_ingress = [i for i in ingress if i["name"] == ingress_name]
    
    if not target_ingress:
        return {"error": "Ingress not found"}
    
    # 2. Тестируем каждый rule
    for rule in target_ingress[0].get("spec", {}).get("rules", []):
        host = rule.get("host", "")
        for path in rule.get("http", {}).get("paths", []):
            path_path = path.get("path", "/")
            service_name = path.get("backend", {}).get("service", {}).get("name", "")
            
            # Тестируем путь
            test_result = self._test_ingress_path(host, path_path, service_name, namespace)
            results["tests"].append(test_result)
    
    return results

def _test_ingress_path(self, host: str, path: str, service_name: str, namespace: str):
    """Тестируем конкретный путь Ingress"""
    # Формируем URL
    url = f"http://{host}{path}" if host else f"http://ingress-ip{path}"
    
    # Тестируем доступность
    http_result = self.performance_tester.http_latency_test("test-pod", url, namespace)
    
    # Тестируем с разными заголовками
    header_tests = []
    for header in ["X-Forwarded-For", "X-Real-IP", "User-Agent"]:
        header_result = self._test_with_header(url, header, namespace)
        header_tests.append(header_result)
    
    return {
        "host": host,
        "path": path,
        "service_name": service_name,
        "http_test": http_result,
        "header_tests": header_tests,
        "overall_status": "SUCCESS" if http_result["status"] == "SUCCESS" else "FAILED"
    }
```

## 📊 **Метрики балансировщиков**

### **1. 📈 Service Metrics**
- **Request Rate** - количество запросов в секунду
- **Response Time** - время ответа
- **Error Rate** - процент ошибок
- **Throughput** - пропускная способность

### **2. 🔄 Load Balancing Metrics**
- **Distribution** - распределение нагрузки
- **Health Check Status** - статус health checks
- **Endpoint Availability** - доступность endpoints
- **Session Affinity** - привязка сессий

### **3. 🚪 Ingress Metrics**
- **Request Routing** - маршрутизация запросов
- **SSL Termination** - завершение SSL
- **Rate Limiting** - ограничение скорости
- **Path-based Routing** - маршрутизация по пути

## 🎯 **Практические команды для тестирования**

### **1. 🔍 Диагностика Service Load Balancing**

```bash
# Проверяем endpoints
kubectl get endpoints api-gateway -n test-apps -o yaml

# Проверяем service
kubectl get service api-gateway -n test-apps -o yaml

# Проверяем pods
kubectl get pods -l app=api-gateway -n test-apps -o wide

# Тестируем DNS
kubectl exec test-pod -- nslookup api-gateway.test-apps.svc.cluster.local
```

### **2. 🚪 Диагностика Ingress Load Balancing**

```bash
# Проверяем Ingress
kubectl get ingress -n test-apps -o yaml

# Проверяем Ingress Controller
kubectl get pods -n ingress-nginx

# Тестируем маршрутизацию
curl -H "Host: api.example.com" http://ingress-ip/health
curl -H "Host: admin.example.com" http://ingress-ip/health
```

### **3. ⚡ Performance Testing**

```bash
# Load test
for i in {1..100}; do
  kubectl exec test-pod -- curl -s http://api-gateway:80/health &
done
wait

# Stress test
time for i in {1..1000}; do
  kubectl exec test-pod -- curl -s http://api-gateway:80/health > /dev/null
done
```

## 🎯 **Заключение**

**Тестирование балансировщиков включает:**

1. **Service Load Balancing** - ClusterIP, NodePort, LoadBalancer
2. **Ingress Load Balancing** - маршрутизация, SSL, rate limiting
3. **Application Load Balancing** - pod-to-pod, service-to-service
4. **Performance Testing** - load, stress, latency
5. **Troubleshooting** - DNS, NetworkPolicy, ресурсы

**Это критически важно для диагностики сетевых проблем в Kubernetes!**
