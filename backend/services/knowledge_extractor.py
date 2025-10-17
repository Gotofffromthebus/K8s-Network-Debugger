"""
Knowledge Extractor - Извлечение знаний из Kubernetes
"""

import logging
import json
import subprocess
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class KubernetesKnowledgeExtractor:
    """Извлекает знания о сетевых проблемах из Kubernetes"""
    
    def __init__(self):
        self.knowledge_base = {}
        self.patterns = {}
        self.rules = {}
    
    def extract_cluster_knowledge(self, namespace: str = "default") -> Dict[str, Any]:
        """Извлекаем знания из кластера"""
        logger.info(f"Извлекаем знания из кластера для namespace: {namespace}")
        
        knowledge = {
            "network_patterns": self._extract_network_patterns(namespace),
            "common_issues": self._extract_common_issues(namespace),
            "best_practices": self._extract_best_practices(namespace),
            "resource_relationships": self._extract_resource_relationships(namespace),
            "performance_baselines": self._extract_performance_baselines(namespace),
            "security_patterns": self._extract_security_patterns(namespace)
        }
        
        return knowledge
    
    def _extract_network_patterns(self, namespace: str) -> Dict[str, Any]:
        """Извлекаем паттерны сетевых проблем"""
        patterns = {}
        
        # 1. Анализируем NetworkPolicy
        network_policies = self._get_network_policies(namespace)
        patterns["network_policy_patterns"] = self._analyze_network_policy_patterns(network_policies)
        
        # 2. Анализируем Service конфигурации
        services = self._get_services(namespace)
        patterns["service_patterns"] = self._analyze_service_patterns(services)
        
        # 3. Анализируем Pod сетевые настройки
        pods = self._get_pods(namespace)
        patterns["pod_network_patterns"] = self._analyze_pod_network_patterns(pods)
        
        return patterns
    
    def _extract_common_issues(self, namespace: str) -> List[Dict[str, Any]]:
        """Извлекаем частые проблемы из логов и событий"""
        issues = []
        
        # 1. Анализируем события кластера
        events = self._get_cluster_events(namespace)
        issues.extend(self._analyze_events_for_issues(events))
        
        # 2. Анализируем логи подов
        pod_logs = self._get_pod_logs(namespace)
        issues.extend(self._analyze_logs_for_issues(pod_logs))
        
        # 3. Анализируем метрики
        metrics = self._get_cluster_metrics(namespace)
        issues.extend(self._analyze_metrics_for_issues(metrics))
        
        return issues
    
    def _extract_best_practices(self, namespace: str) -> Dict[str, Any]:
        """Извлекаем лучшие практики из успешных конфигураций"""
        best_practices = {}
        
        # 1. Анализируем успешные NetworkPolicy
        successful_policies = self._find_successful_network_policies(namespace)
        best_practices["network_policy_best_practices"] = self._analyze_successful_policies(successful_policies)
        
        # 2. Анализируем оптимальные Service конфигурации
        optimal_services = self._find_optimal_services(namespace)
        best_practices["service_best_practices"] = self._analyze_optimal_services(optimal_services)
        
        # 3. Анализируем производительные Pod конфигурации
        performant_pods = self._find_performant_pods(namespace)
        best_practices["pod_best_practices"] = self._analyze_performant_pods(performant_pods)
        
        return best_practices
    
    def _extract_resource_relationships(self, namespace: str) -> Dict[str, Any]:
        """Извлекаем отношения между ресурсами"""
        relationships = {}
        
        # 1. Service -> Pod relationships
        services = self._get_services(namespace)
        pods = self._get_pods(namespace)
        relationships["service_pod_mappings"] = self._map_services_to_pods(services, pods)
        
        # 2. NetworkPolicy -> Pod relationships
        network_policies = self._get_network_policies(namespace)
        relationships["policy_pod_mappings"] = self._map_policies_to_pods(network_policies, pods)
        
        # 3. Ingress -> Service relationships
        ingress = self._get_ingress(namespace)
        relationships["ingress_service_mappings"] = self._map_ingress_to_services(ingress, services)
        
        return relationships
    
    def _extract_performance_baselines(self, namespace: str) -> Dict[str, Any]:
        """Извлекаем базовые показатели производительности"""
        baselines = {}
        
        # 1. Измеряем текущую производительность
        current_performance = self._measure_current_performance(namespace)
        baselines["current_performance"] = current_performance
        
        # 2. Анализируем исторические данные
        historical_data = self._get_historical_performance_data(namespace)
        baselines["historical_baselines"] = self._analyze_historical_data(historical_data)
        
        # 3. Определяем пороговые значения
        thresholds = self._calculate_performance_thresholds(current_performance, historical_data)
        baselines["performance_thresholds"] = thresholds
        
        return baselines
    
    def _extract_security_patterns(self, namespace: str) -> Dict[str, Any]:
        """Извлекаем паттерны безопасности"""
        security_patterns = {}
        
        # 1. Анализируем NetworkPolicy для безопасности
        network_policies = self._get_network_policies(namespace)
        security_patterns["network_security_patterns"] = self._analyze_network_security(network_policies)
        
        # 2. Анализируем RBAC
        rbac = self._get_rbac_configuration(namespace)
        security_patterns["rbac_patterns"] = self._analyze_rbac_patterns(rbac)
        
        # 3. Анализируем Pod Security Standards
        pod_security = self._get_pod_security_standards(namespace)
        security_patterns["pod_security_patterns"] = self._analyze_pod_security(pod_security)
        
        return security_patterns
    
    def _analyze_network_policy_patterns(self, policies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Анализируем паттерны NetworkPolicy"""
        patterns = {
            "common_selectors": {},
            "common_rules": {},
            "blocking_patterns": [],
            "allowing_patterns": []
        }
        
        for policy in policies:
            # Анализируем селекторы
            selector = policy.get("spec", {}).get("podSelector", {})
            if selector:
                selector_key = str(selector)
                patterns["common_selectors"][selector_key] = patterns["common_selectors"].get(selector_key, 0) + 1
            
            # Анализируем правила
            ingress_rules = policy.get("spec", {}).get("ingress", [])
            egress_rules = policy.get("spec", {}).get("egress", [])
            
            if not ingress_rules and not egress_rules:
                patterns["blocking_patterns"].append({
                    "policy_name": policy.get("metadata", {}).get("name"),
                    "type": "deny_all",
                    "description": "Policy blocks all traffic"
                })
            else:
                patterns["allowing_patterns"].append({
                    "policy_name": policy.get("metadata", {}).get("name"),
                    "ingress_rules": len(ingress_rules),
                    "egress_rules": len(egress_rules)
                })
        
        return patterns
    
    def _analyze_service_patterns(self, services: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Анализируем паттерны Service"""
        patterns = {
            "common_ports": {},
            "service_types": {},
            "selector_patterns": {},
            "endpoint_patterns": {}
        }
        
        for service in services:
            # Анализируем порты
            ports = service.get("spec", {}).get("ports", [])
            for port in ports:
                port_num = port.get("port")
                if port_num:
                    patterns["common_ports"][port_num] = patterns["common_ports"].get(port_num, 0) + 1
            
            # Анализируем типы сервисов
            service_type = service.get("spec", {}).get("type", "ClusterIP")
            patterns["service_types"][service_type] = patterns["service_types"].get(service_type, 0) + 1
            
            # Анализируем селекторы
            selector = service.get("spec", {}).get("selector", {})
            if selector:
                selector_key = str(selector)
                patterns["selector_patterns"][selector_key] = patterns["selector_patterns"].get(selector_key, 0) + 1
        
        return patterns
    
    def _analyze_pod_network_patterns(self, pods: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Анализируем сетевые паттерны подов"""
        patterns = {
            "network_modes": {},
            "dns_configs": {},
            "host_network_usage": 0,
            "common_annotations": {}
        }
        
        for pod in pods:
            spec = pod.get("spec", {})
            
            # Анализируем hostNetwork
            if spec.get("hostNetwork"):
                patterns["host_network_usage"] += 1
            
            # Анализируем DNS конфигурацию
            dns_config = spec.get("dnsConfig", {})
            if dns_config:
                dns_key = str(dns_config)
                patterns["dns_configs"][dns_key] = patterns["dns_configs"].get(dns_key, 0) + 1
            
            # Анализируем аннотации
            annotations = pod.get("metadata", {}).get("annotations", {})
            for key, value in annotations.items():
                if "network" in key.lower() or "dns" in key.lower():
                    patterns["common_annotations"][key] = patterns["common_annotations"].get(key, 0) + 1
        
        return patterns
    
    def _get_network_policies(self, namespace: str) -> List[Dict[str, Any]]:
        """Получаем NetworkPolicy"""
        try:
            result = subprocess.run(
                f"kubectl get networkpolicies -n {namespace} -o json",
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get("items", [])
        except Exception as e:
            logger.error(f"Ошибка получения NetworkPolicy: {e}")
        return []
    
    def _get_services(self, namespace: str) -> List[Dict[str, Any]]:
        """Получаем Services"""
        try:
            result = subprocess.run(
                f"kubectl get services -n {namespace} -o json",
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get("items", [])
        except Exception as e:
            logger.error(f"Ошибка получения Services: {e}")
        return []
    
    def _get_pods(self, namespace: str) -> List[Dict[str, Any]]:
        """Получаем Pods"""
        try:
            result = subprocess.run(
                f"kubectl get pods -n {namespace} -o json",
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get("items", [])
        except Exception as e:
            logger.error(f"Ошибка получения Pods: {e}")
        return []
    
    def _get_cluster_events(self, namespace: str) -> List[Dict[str, Any]]:
        """Получаем события кластера"""
        try:
            result = subprocess.run(
                f"kubectl get events -n {namespace} --sort-by='.lastTimestamp' -o json",
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get("items", [])
        except Exception as e:
            logger.error(f"Ошибка получения событий: {e}")
        return []
    
    def _get_pod_logs(self, namespace: str) -> Dict[str, str]:
        """Получаем логи подов"""
        logs = {}
        pods = self._get_pods(namespace)
        
        for pod in pods:
            pod_name = pod.get("metadata", {}).get("name")
            if pod_name:
                try:
                    result = subprocess.run(
                        f"kubectl logs {pod_name} -n {namespace} --tail=100",
                        shell=True,
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    if result.returncode == 0:
                        logs[pod_name] = result.stdout
                except Exception as e:
                    logger.error(f"Ошибка получения логов для {pod_name}: {e}")
        
        return logs
    
    def _get_cluster_metrics(self, namespace: str) -> Dict[str, Any]:
        """Получаем метрики кластера"""
        # TODO: Интеграция с Prometheus или metrics-server
        return {}
    
    def _analyze_events_for_issues(self, events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Анализируем события на предмет проблем"""
        issues = []
        
        for event in events:
            event_type = event.get("type", "")
            reason = event.get("reason", "")
            message = event.get("message", "")
            
            # Ищем сетевые проблемы в событиях
            if any(keyword in message.lower() for keyword in ["network", "dns", "connection", "timeout", "refused"]):
                issues.append({
                    "type": "Event Analysis",
                    "severity": "warning" if event_type == "Warning" else "info",
                    "description": f"Event: {reason} - {message}",
                    "source": "cluster_events",
                    "timestamp": event.get("lastTimestamp")
                })
        
        return issues
    
    def _analyze_logs_for_issues(self, logs: Dict[str, str]) -> List[Dict[str, Any]]:
        """Анализируем логи на предмет проблем"""
        issues = []
        
        for pod_name, log_content in logs.items():
            # Ищем сетевые ошибки в логах
            error_patterns = [
                "connection refused",
                "timeout",
                "dns resolution failed",
                "network unreachable",
                "no route to host"
            ]
            
            for pattern in error_patterns:
                if pattern in log_content.lower():
                    issues.append({
                        "type": "Log Analysis",
                        "severity": "medium",
                        "description": f"Pod {pod_name}: Found '{pattern}' in logs",
                        "source": "pod_logs",
                        "pod_name": pod_name
                    })
        
        return issues
    
    def _analyze_metrics_for_issues(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Анализируем метрики на предмет проблем"""
        # TODO: Реализовать анализ метрик
        return []
    
    def _find_successful_network_policies(self, namespace: str) -> List[Dict[str, Any]]:
        """Находим успешные NetworkPolicy"""
        # TODO: Определить критерии успешности
        return []
    
    def _find_optimal_services(self, namespace: str) -> List[Dict[str, Any]]:
        """Находим оптимальные Service конфигурации"""
        # TODO: Определить критерии оптимальности
        return []
    
    def _find_performant_pods(self, namespace: str) -> List[Dict[str, Any]]:
        """Находим производительные Pod конфигурации"""
        # TODO: Определить критерии производительности
        return []
    
    def _analyze_successful_policies(self, policies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Анализируем успешные политики"""
        # TODO: Реализовать анализ
        return {}
    
    def _analyze_optimal_services(self, services: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Анализируем оптимальные сервисы"""
        # TODO: Реализовать анализ
        return {}
    
    def _analyze_performant_pods(self, pods: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Анализируем производительные поды"""
        # TODO: Реализовать анализ
        return {}
    
    def _map_services_to_pods(self, services: List[Dict[str, Any]], pods: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Маппинг сервисов к подам"""
        mappings = {}
        
        for service in services:
            service_name = service.get("metadata", {}).get("name")
            selector = service.get("spec", {}).get("selector", {})
            
            matching_pods = []
            for pod in pods:
                pod_labels = pod.get("metadata", {}).get("labels", {})
                if self._labels_match_selector(pod_labels, selector):
                    matching_pods.append(pod.get("metadata", {}).get("name"))
            
            mappings[service_name] = matching_pods
        
        return mappings
    
    def _map_policies_to_pods(self, policies: List[Dict[str, Any]], pods: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Маппинг политик к подам"""
        mappings = {}
        
        for policy in policies:
            policy_name = policy.get("metadata", {}).get("name")
            selector = policy.get("spec", {}).get("podSelector", {})
            
            matching_pods = []
            for pod in pods:
                pod_labels = pod.get("metadata", {}).get("labels", {})
                if self._labels_match_selector(pod_labels, selector):
                    matching_pods.append(pod.get("metadata", {}).get("name"))
            
            mappings[policy_name] = matching_pods
        
        return mappings
    
    def _map_ingress_to_services(self, ingress: List[Dict[str, Any]], services: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Маппинг ingress к сервисам"""
        # TODO: Реализовать маппинг
        return {}
    
    def _measure_current_performance(self, namespace: str) -> Dict[str, Any]:
        """Измеряем текущую производительность"""
        # TODO: Реализовать измерение производительности
        return {}
    
    def _get_historical_performance_data(self, namespace: str) -> Dict[str, Any]:
        """Получаем исторические данные производительности"""
        # TODO: Реализовать получение исторических данных
        return {}
    
    def _analyze_historical_data(self, historical_data: Dict[str, Any]) -> Dict[str, Any]:
        """Анализируем исторические данные"""
        # TODO: Реализовать анализ
        return {}
    
    def _calculate_performance_thresholds(self, current: Dict[str, Any], historical: Dict[str, Any]) -> Dict[str, Any]:
        """Вычисляем пороговые значения производительности"""
        # TODO: Реализовать вычисление порогов
        return {}
    
    def _get_ingress(self, namespace: str) -> List[Dict[str, Any]]:
        """Получаем Ingress"""
        try:
            result = subprocess.run(
                f"kubectl get ingress -n {namespace} -o json",
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get("items", [])
        except Exception as e:
            logger.error(f"Ошибка получения Ingress: {e}")
        return []
    
    def _get_rbac_configuration(self, namespace: str) -> Dict[str, Any]:
        """Получаем RBAC конфигурацию"""
        # TODO: Реализовать получение RBAC
        return {}
    
    def _get_pod_security_standards(self, namespace: str) -> Dict[str, Any]:
        """Получаем Pod Security Standards"""
        # TODO: Реализовать получение PSS
        return {}
    
    def _analyze_network_security(self, policies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Анализируем сетевую безопасность"""
        # TODO: Реализовать анализ
        return {}
    
    def _analyze_rbac_patterns(self, rbac: Dict[str, Any]) -> Dict[str, Any]:
        """Анализируем RBAC паттерны"""
        # TODO: Реализовать анализ
        return {}
    
    def _analyze_pod_security(self, pod_security: Dict[str, Any]) -> Dict[str, Any]:
        """Анализируем Pod Security"""
        # TODO: Реализовать анализ
        return {}
    
    def _labels_match_selector(self, labels: Dict[str, str], selector: Dict[str, str]) -> bool:
        """Проверяем, соответствуют ли labels селектору"""
        for key, value in selector.items():
            if labels.get(key) != value:
                return False
        return True
