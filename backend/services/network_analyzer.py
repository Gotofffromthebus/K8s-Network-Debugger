"""
Network Analyzer - Реальный анализ сетевых проблем
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from backend.services.kubernetes_service import KubernetesService
from backend.services.local_ai_engine import LocalAIAnalyzer
from backend.services.performance_tester import PerformanceTester

logger = logging.getLogger(__name__)

class NetworkAnalyzer:
    """Анализатор сетевых проблем в Kubernetes"""
    
    def __init__(self):
        self.k8s_service = KubernetesService()
        self.local_ai = LocalAIAnalyzer()
        self.performance_tester = PerformanceTester()
        
    def analyze_namespace(self, namespace: str) -> Dict[str, Any]:
        """Полный анализ namespace"""
        logger.info(f"Начинаем анализ namespace: {namespace}")
        
        # Получаем ресурсы
        pods = self.k8s_service.get_pods(namespace)
        services = self.k8s_service.get_services(namespace)
        policies = self.k8s_service.get_network_policies(namespace)
        
        # Анализируем проблемы
        issues = []
        
        # 1. Анализ подов
        pod_issues = self._analyze_pods(pods)
        issues.extend(pod_issues)
        
        # 2. Анализ сервисов
        service_issues = self._analyze_services(services, pods)
        issues.extend(service_issues)
        
        # 3. Анализ NetworkPolicy
        policy_issues = self._analyze_network_policies(policies)
        issues.extend(policy_issues)
        
        # 4. Тесты связности
        connectivity_results = self._test_connectivity(pods, namespace)
        
        # 5. DNS анализ
        dns_results = self._analyze_dns(pods, services, namespace)
        
        # 6. Анализ производительности
        performance_issues = self._analyze_performance(pods, namespace)
        issues.extend(performance_issues)
        
        result = {
            "namespace": namespace,
            "timestamp": datetime.now().isoformat(),
            "pods": pods,
            "services": services,
            "network_policies": policies,
            "connectivity_tests": connectivity_results,
            "dns_analysis": dns_results,
            "issues": issues,
            "statistics": {
                "total_pods": len(pods),
                "healthy_pods": len([p for p in pods if p["status"] == "Running"]),
                "total_services": len(services),
                "total_policies": len(policies),
                "total_issues": len(issues),
                "critical_issues": len([i for i in issues if i["severity"] == "critical"]),
                "high_issues": len([i for i in issues if i["severity"] == "high"]),
                "medium_issues": len([i for i in issues if i["severity"] == "medium"]),
                "low_issues": len([i for i in issues if i["severity"] == "low"])
            }
        }
        
        logger.info(f"Анализ завершен. Найдено проблем: {len(issues)}")
        return result
    
    def _analyze_pods(self, pods: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Анализ состояния подов"""
        issues = []
        
        for pod in pods:
            # Проверяем статус пода
            if pod["status"] != "Running":
                issues.append({
                    "type": "Pod Status",
                    "severity": "high",
                    "description": f"Pod {pod['name']} is not running (status: {pod['status']})",
                    "affected_components": [pod["name"]],
                    "recommendations": [
                        "Check pod logs: kubectl logs {pod['name']}",
                        "Check pod events: kubectl describe pod {pod['name']}",
                        "Verify resource limits and requests"
                    ]
                })
            
            # Проверяем количество перезапусков
            if pod["restarts"] > 5:
                issues.append({
                    "type": "Pod Restarts",
                    "severity": "medium",
                    "description": f"Pod {pod['name']} has {pod['restarts']} restarts",
                    "affected_components": [pod["name"]],
                    "recommendations": [
                        "Check application logs for errors",
                        "Review resource limits",
                        "Check health checks configuration"
                    ]
                })
            
            # Проверяем готовность
            if not pod["ready"]:
                issues.append({
                    "type": "Pod Readiness",
                    "severity": "high",
                    "description": f"Pod {pod['name']} is not ready",
                    "affected_components": [pod["name"]],
                    "recommendations": [
                        "Check readiness probe configuration",
                        "Verify application is responding on health check endpoint"
                    ]
                })
        
        return issues
    
    def _analyze_services(self, services: List[Dict[str, Any]], pods: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Анализ сервисов"""
        issues = []
        
        for service in services:
            # Проверяем селекторы сервиса
            if service["selector"]:
                matching_pods = []
                for pod in pods:
                    if all(pod["labels"].get(k) == v for k, v in service["selector"].items()):
                        matching_pods.append(pod["name"])
                
                if not matching_pods:
                    issues.append({
                        "type": "Service Selector",
                        "severity": "high",
                        "description": f"Service {service['name']} has no matching pods",
                        "affected_components": [service["name"]],
                        "recommendations": [
                            "Check service selector labels",
                            "Verify pod labels match service selector",
                            "Check if pods are in the same namespace"
                        ]
                    })
            
            # Проверяем порты
            if not service["ports"]:
                issues.append({
                    "type": "Service Ports",
                    "severity": "medium",
                    "description": f"Service {service['name']} has no ports defined",
                    "affected_components": [service["name"]],
                    "recommendations": [
                        "Define service ports",
                        "Verify port configuration matches pod ports"
                    ]
                })
        
        return issues
    
    def _analyze_network_policies(self, policies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Анализ NetworkPolicy"""
        issues = []
        
        for policy in policies:
            # Проверяем пустые политики (deny-all)
            if not policy["ingress_rules"] and not policy["egress_rules"]:
                issues.append({
                    "type": "NetworkPolicy",
                    "severity": "medium",
                    "description": f"NetworkPolicy {policy['name']} has no rules (deny-all)",
                    "affected_components": ["all pods"],
                    "recommendations": [
                        "Add specific ingress/egress rules",
                        "Review network requirements",
                        "Consider using default-deny with specific allows"
                    ]
                })
            
            # Проверяем слишком открытые политики
            if policy["ingress_rules"]:
                for rule in policy["ingress_rules"]:
                    if not rule.get("from") and not rule.get("ports"):
                        issues.append({
                            "type": "NetworkPolicy",
                            "severity": "low",
                            "description": f"NetworkPolicy {policy['name']} has overly permissive ingress rule",
                            "affected_components": ["all pods"],
                            "recommendations": [
                                "Restrict ingress rules to specific sources",
                                "Define specific ports and protocols"
                            ]
                        })
        
        return issues
    
    def _test_connectivity(self, pods: List[Dict[str, Any]], namespace: str) -> List[Dict[str, Any]]:
        """Тестирование связности между подами"""
        results = []
        
        # Тестируем связность между всеми подами
        for i, source_pod in enumerate(pods):
            for j, target_pod in enumerate(pods):
                if i != j and source_pod["status"] == "Running" and target_pod["status"] == "Running":
                    result = self.k8s_service.test_pod_connectivity(
                        source_pod["name"], 
                        target_pod["name"], 
                        namespace
                    )
                    results.append(result)
        
        return results
    
    def comprehensive_analysis(self, namespace: str) -> Dict[str, Any]:
        """Комплексный анализ с Local AI и тестами производительности"""
        logger.info(f"Начинаем комплексный анализ namespace: {namespace}")
        
        # 1. Собираем данные кластера
        cluster_data = self._collect_cluster_data(namespace)
        
        # 2. Выполняем тесты производительности
        performance_data = self._run_performance_tests(cluster_data, namespace)
        
        # 3. Local AI анализ с извлечением знаний
        ai_analysis = self.local_ai.analyze(cluster_data, performance_data, namespace)
        
        # 4. Объединяем результаты
        comprehensive_results = {
            "namespace": namespace,
            "timestamp": datetime.now().isoformat(),
            "cluster_data": cluster_data,
            "performance_data": performance_data,
            "ai_analysis": ai_analysis,
            "summary": {
                "total_pods": len(cluster_data.get("pods", [])),
                "total_services": len(cluster_data.get("services", [])),
                "total_network_policies": len(cluster_data.get("network_policies", [])),
                "total_issues": ai_analysis.get("total_issues", 0),
                "health_score": ai_analysis.get("summary", {}).get("health_score", 0),
                "status": ai_analysis.get("summary", {}).get("status", "unknown")
            }
        }
        
        return comprehensive_results
    
    def _collect_cluster_data(self, namespace: str) -> Dict[str, Any]:
        """Собираем все данные кластера"""
        logger.info(f"Собираем данные кластера для namespace: {namespace}")
        
        cluster_data = {
            "pods": self.k8s_service.get_pods(namespace),
            "services": self.k8s_service.get_services(namespace),
            "network_policies": self.k8s_service.get_network_policies(namespace),
            "nodes": self.k8s_service.get_nodes(),
            "endpoints": [],  # TODO: Implement get_endpoints
            "ingress": [],    # TODO: Implement get_ingress
            "configmaps": [], # TODO: Implement get_configmaps
            "secrets": []     # TODO: Implement get_secrets_metadata
        }
        
        return cluster_data
    
    def _run_performance_tests(self, cluster_data: Dict[str, Any], namespace: str) -> Dict[str, Any]:
        """Выполняем тесты производительности"""
        logger.info("Выполняем тесты производительности")
        
        pods = cluster_data.get("pods", [])
        services = cluster_data.get("services", [])
        
        if not pods or not services:
            return {"connectivity_tests": []}
        
        # Выбираем поды для тестирования
        test_pods = [p for p in pods if p.get("ready", False) and p.get("status") == "Running"][:3]
        test_services = [s for s in services if s.get("type") == "ClusterIP"][:3]
        
        # Создаем пары для тестирования
        test_pairs = []
        for pod in test_pods:
            for service in test_services:
                test_pairs.append((pod["name"], service["name"]))
        
        # Выполняем тесты
        connectivity_results = self.performance_tester.batch_test_connectivity(test_pairs, namespace)
        
        # Генерируем отчет
        performance_report = self.performance_tester.generate_performance_report(connectivity_results)
        
        return {
            "connectivity_tests": connectivity_results,
            "performance_report": performance_report
        }
    
    def _analyze_dns(self, pods: List[Dict[str, Any]], services: List[Dict[str, Any]], namespace: str) -> Dict[str, Any]:
        """Анализ DNS разрешения"""
        dns_results = {}
        
        if not pods:
            return dns_results
        
        test_pod = pods[0]["name"]
        
        for service in services:
            service_name = service["name"]
            fqdn = f"{service_name}.{namespace}.svc.cluster.local"
            
            result = self.k8s_service.test_dns_resolution(test_pod, fqdn, namespace)
            dns_results[fqdn] = {
                "service": service_name,
                "expected_ip": service["cluster_ip"],
                "resolved": result["resolved"],
                "output": result["output"]
            }
        
        return dns_results
    
    def _analyze_performance(self, pods: List[Dict[str, Any]], namespace: str) -> List[Dict[str, Any]]:
        """Анализ производительности"""
        issues = []
        
        # Здесь можно добавить анализ метрик производительности
        # Например, проверка использования ресурсов, latency и т.д.
        
        return issues
    
    def get_connectivity_matrix(self, namespace: str) -> Dict[str, Any]:
        """Получение матрицы связности"""
        pods = self.k8s_service.get_pods(namespace)
        matrix = {}
        
        for source_pod in pods:
            matrix[source_pod["name"]] = {}
            for target_pod in pods:
                if source_pod["name"] != target_pod["name"]:
                    result = self.k8s_service.test_pod_connectivity(
                        source_pod["name"], 
                        target_pod["name"], 
                        namespace
                    )
                    matrix[source_pod["name"]][target_pod["name"]] = {
                        "ping": result["ping"],
                        "http": result["http"],
                        "status": "OK" if result["ping"] == "OK" and result["http"] == "OK" else "FAILED"
                    }
        
        return matrix
    
    def generate_recommendations(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Генерация рекомендаций на основе анализа"""
        recommendations = []
        
        for issue in analysis_result["issues"]:
            if issue["type"] == "NetworkPolicy" and issue["severity"] == "medium":
                recommendations.append({
                    "type": "fix",
                    "title": "Configure NetworkPolicy rules",
                    "description": issue["description"],
                    "confidence": 0.9,
                    "yaml_patch": self._generate_network_policy_fix(issue),
                    "kubectl_command": "kubectl apply -f network-policy-fix.yaml"
                })
            
            elif issue["type"] == "Service Selector":
                recommendations.append({
                    "type": "fix",
                    "title": "Fix service selector",
                    "description": issue["description"],
                    "confidence": 0.95,
                    "recommendations": issue["recommendations"]
                })
        
        return recommendations
    
    def _generate_network_policy_fix(self, issue: Dict[str, Any]) -> str:
        """Генерация YAML для исправления NetworkPolicy"""
        return """apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-specific-traffic
  namespace: default
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: api-gateway
    ports:
    - protocol: TCP
      port: 8080
  egress:
  - to:
    - podSelector:
        matchLabels:
          app: payment-service
    ports:
    - protocol: TCP
      port: 8080"""

