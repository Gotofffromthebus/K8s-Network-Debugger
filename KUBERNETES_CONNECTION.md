# ☸️ Kubernetes Connection Guide

## 🏗️ Как работает Kubernetes

### **1. Архитектура Kubernetes:**

```
┌─────────────────────────────────────────────────────────────────┐
│                    Kubernetes Cluster                          │
├─────────────────────────────────────────────────────────────────┤
│  🎛️ Control Plane (Master Nodes)                              │
│  ├── API Server (kube-apiserver) - главный API                │
│  ├── etcd - база данных кластера                              │
│  ├── Scheduler (kube-scheduler) - планировщик подов           │
│  ├── Controller Manager - контроллеры                         │
│  └── Cloud Controller Manager - облачные контроллеры          │
├─────────────────────────────────────────────────────────────────┤
│  🖥️ Worker Nodes                                              │
│  ├── kubelet - агент на каждом узле                          │
│  ├── kube-proxy - сетевой прокси                             │
│  ├── Container Runtime (Docker/containerd) - контейнеры      │
│  └── CNI Plugin (Calico/Flannel/Cilium) - сетевой плагин     │
└─────────────────────────────────────────────────────────────────┘
```

### **2. 🔌 Как наш дебагер подключается:**

#### **A. Через kubectl (текущий способ):**
```bash
# Наш дебагер использует kubectl команды
kubectl get pods -n default
kubectl get services -n default
kubectl get networkpolicies -n default
kubectl exec pod-name -- ping target-ip
```

#### **B. Через Kubernetes API (прямое подключение):**
```python
# Прямое подключение к API Server
from kubernetes import client, config

# Загружаем конфигурацию
config.load_kube_config()  # Из ~/.kube/config

# Создаем клиент
v1 = client.CoreV1Api()

# Получаем поды
pods = v1.list_namespaced_pod(namespace="default")
```

## 🔍 **Детальный разбор подключения:**

### **1. 📁 Конфигурация подключения:**

#### **kubeconfig файл (~/.kube/config):**
```yaml
apiVersion: v1
kind: Config
clusters:
- cluster:
    server: https://kubernetes.docker.internal:6443  # API Server URL
    certificate-authority-data: LS0tLS1CRUdJTi...    # CA сертификат
  name: kind-knd-test
contexts:
- context:
    cluster: kind-knd-test
    user: kind-knd-test
  name: kind-knd-test
current-context: kind-knd-test
users:
- name: kind-knd-test
  user:
    client-certificate-data: LS0tLS1CRUdJTi...        # Клиентский сертификат
    client-key-data: LS0tLS1CRUdJTi...                # Приватный ключ
```

### **2. 🔐 Аутентификация:**

#### **Способы аутентификации:**
1. **Client Certificates** - сертификаты (текущий)
2. **Service Account Tokens** - токены сервисных аккаунтов
3. **OIDC** - OpenID Connect
4. **Webhook** - внешние системы аутентификации

### **3. 🌐 Сетевые компоненты:**

#### **CNI Plugins (Container Network Interface):**
- **Calico** - политики сети, BGP маршрутизация
- **Flannel** - простой overlay network
- **Cilium** - eBPF-based networking
- **Weave** - mesh networking

#### **Service Types:**
- **ClusterIP** - внутренний IP кластера
- **NodePort** - порт на каждом узле
- **LoadBalancer** - внешний балансировщик
- **ExternalName** - внешний DNS

## 🔧 **Как наш дебагер работает с кластером:**

### **1. 📊 Сбор данных:**

```python
# backend/services/kubernetes_service.py
class KubernetesService:
    def get_pods(self, namespace: str):
        # Выполняем kubectl команду
        result = subprocess.run(
            f"kubectl get pods -n {namespace} -o json",
            shell=True, capture_output=True, text=True
        )
        return json.loads(result.stdout)
    
    def get_services(self, namespace: str):
        # Получаем сервисы
        result = subprocess.run(
            f"kubectl get services -n {namespace} -o json",
            shell=True, capture_output=True, text=True
        )
        return json.loads(result.stdout)
```

### **2. ⚡ Тестирование производительности:**

```python
# backend/services/performance_tester.py
class PerformanceTester:
    def ping_test(self, source_pod: str, target_ip: str, namespace: str):
        # Выполняем ping из пода
        command = f"kubectl exec {source_pod} -n {namespace} -- ping -c 3 {target_ip}"
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return self._parse_ping_output(result.stdout)
```

### **3. 🧠 Извлечение знаний:**

```python
# backend/services/knowledge_extractor.py
class KubernetesKnowledgeExtractor:
    def extract_cluster_knowledge(self, namespace: str):
        # Анализируем NetworkPolicy
        policies = self._get_network_policies(namespace)
        
        # Анализируем события
        events = self._get_cluster_events(namespace)
        
        # Анализируем логи
        logs = self._get_pod_logs(namespace)
        
        return {
            "network_patterns": self._analyze_network_patterns(policies),
            "common_issues": self._analyze_events_for_issues(events),
            "log_issues": self._analyze_logs_for_issues(logs)
        }
```

## 🚀 **Практический пример:**

### **1. Подключение к кластеру:**
```bash
# Проверяем подключение
kubectl cluster-info

# Вывод:
# Kubernetes control plane is running at https://kubernetes.docker.internal:6443
# CoreDNS is running at https://kubernetes.docker.internal:6443/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy
```

### **2. Сбор данных:**
```bash
# Получаем поды
kubectl get pods -n test-apps

# Вывод:
# NAME                              READY   STATUS    RESTARTS   AGE
# api-gateway-6c586cff56-nldnn      1/1     Running   0          2h
# orders-service-5cd799b88-vg79b    1/1     Running   0          2h
# payment-service-64d98564fc-vql26  1/1     Running   0          2h
# user-service-7f8b9c5d4-xyz12      1/1     Running   0          2h
```

### **3. Тестирование связности:**
```bash
# Ping тест между подами
kubectl exec api-gateway-6c586cff56-nldnn -n test-apps -- ping -c 3 orders-service

# Вывод:
# PING orders-service.test-apps.svc.cluster.local (10.96.0.1) 56(84) bytes of data.
# 64 bytes from orders-service.test-apps.svc.cluster.local (10.96.0.1): icmp_seq=1 ttl=64 time=0.123 ms
# 64 bytes from orders-service.test-apps.svc.cluster.local (10.96.0.1): icmp_seq=2 ttl=64 time=0.098 ms
# 64 bytes from orders-service.test-apps.svc.cluster.local (10.96.0.1): icmp_seq=3 ttl=64 time=0.112 ms
```

## 🔍 **Детальный анализ сетевых компонентов:**

### **1. 🌐 Сетевая модель Kubernetes:**

#### **Pod Network:**
- Каждый под получает уникальный IP
- Поды могут общаться напрямую по IP
- DNS разрешение через CoreDNS

#### **Service Network:**
- Виртуальный IP для группы подов
- Load balancing между подами
- Service discovery через DNS

#### **Ingress Network:**
- Внешний доступ к сервисам
- HTTP/HTTPS маршрутизация
- SSL termination

### **2. 🔒 Network Policies:**

```yaml
# Пример NetworkPolicy
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-all
  namespace: test-apps
spec:
  podSelector: {}  # Применяется ко всем подам
  policyTypes:
  - Ingress
  - Egress
  # Нет правил = блокирует весь трафик
```

### **3. 📊 DNS Resolution:**

```bash
# DNS имена в Kubernetes
pod-name.namespace.svc.cluster.local
service-name.namespace.svc.cluster.local
service-name.namespace.svc.cluster.local.svc.cluster.local
```

## 🛠️ **Как наш дебагер анализирует сеть:**

### **1. 📋 Сбор информации:**
```python
def analyze_network(self, namespace: str):
    # 1. Получаем все ресурсы
    pods = self.get_pods(namespace)
    services = self.get_services(namespace)
    policies = self.get_network_policies(namespace)
    
    # 2. Анализируем связи
    service_pod_mappings = self._map_services_to_pods(services, pods)
    policy_pod_mappings = self._map_policies_to_pods(policies, pods)
    
    # 3. Тестируем связность
    connectivity_tests = self._test_connectivity(pods, services)
    
    return {
        "resources": {"pods": pods, "services": services, "policies": policies},
        "mappings": {"service_pods": service_pod_mappings, "policy_pods": policy_pod_mappings},
        "connectivity": connectivity_tests
    }
```

### **2. 🔍 Обнаружение проблем:**
```python
def detect_issues(self, analysis_data):
    issues = []
    
    # Проверяем NetworkPolicy
    for policy in analysis_data["policies"]:
        if self._is_deny_all_policy(policy):
            issues.append({
                "type": "NetworkPolicy",
                "severity": "high",
                "description": f"Policy {policy['name']} blocks all traffic"
            })
    
    # Проверяем связность
    for test in analysis_data["connectivity"]:
        if test["success_rate"] < 0.8:
            issues.append({
                "type": "Connectivity",
                "severity": "medium",
                "description": f"Low connectivity: {test['success_rate']:.1%}"
            })
    
    return issues
```

## 🎯 **Практические команды для понимания:**

### **1. Проверка кластера:**
```bash
# Информация о кластере
kubectl cluster-info

# Узлы кластера
kubectl get nodes -o wide

# Namespace'ы
kubectl get namespaces
```

### **2. Анализ сети:**
```bash
# Сетевые политики
kubectl get networkpolicies -A

# Сервисы
kubectl get services -A

# Endpoints
kubectl get endpoints -A
```

### **3. Тестирование связности:**
```bash
# DNS тест
kubectl exec pod-name -- nslookup service-name

# Ping тест
kubectl exec pod-name -- ping service-name

# HTTP тест
kubectl exec pod-name -- curl http://service-name:port
```

## 🔧 **Настройка для разработки:**

### **1. Local Development:**
```bash
# Kind кластер
kind create cluster --name knd-test

# Проверка
kubectl cluster-info --context kind-knd-test
```

### **2. Production:**
```bash
# Настройка kubeconfig
export KUBECONFIG=/path/to/kubeconfig

# Проверка подключения
kubectl auth can-i get pods
```

## 📊 **Мониторинг и отладка:**

### **1. Логи кластера:**
```bash
# Логи API Server
kubectl logs -n kube-system kube-apiserver-kind-control-plane

# Логи kubelet
kubectl logs -n kube-system kubelet-kind-control-plane
```

### **2. Сетевые метрики:**
```bash
# Метрики подов
kubectl top pods

# Метрики узлов
kubectl top nodes
```

## 🎯 **Заключение:**

**Наш дебагер подключается к Kubernetes через:**

1. **kubectl** - выполнение команд
2. **Kubernetes API** - прямое подключение
3. **kubeconfig** - конфигурация аутентификации
4. **Service Account** - токены для доступа

**Анализирует:**
- Pods, Services, NetworkPolicies
- Сетевую связность
- DNS разрешение
- Производительность

**Это позволяет нам понимать и диагностировать сетевые проблемы в кластере!**
