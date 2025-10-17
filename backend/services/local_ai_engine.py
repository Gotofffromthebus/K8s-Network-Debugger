"""
Local AI Engine - Набор функций для анализа без внешних API
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import statistics
from backend.services.knowledge_extractor import KubernetesKnowledgeExtractor

logger = logging.getLogger(__name__)

class NetworkRuleEngine:
    """Движок правил для анализа сетевых проблем"""
    
    def __init__(self):
        self.rules = [
            self.deny_all_policy_rule,
            self.missing_service_selector_rule,
            self.dns_configuration_rule,
            self.port_conflict_rule,
            self.resource_exhaustion_rule,
            self.pod_readiness_rule,
            self.service_endpoint_rule,
        ]
    
    def deny_all_policy_rule(self, cluster_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Правило: если есть deny-all NetworkPolicy"""
        for policy in cluster_data.get("network_policies", []):
            if policy.get("name") == "deny-all" and not policy.get("ingress_rules"):
                return {
                    "type": "NetworkPolicy",
                    "severity": "high",
                    "description": "NetworkPolicy 'deny-all' блокирует весь трафик",
                    "fix": "Добавить ingress правила или удалить политику",
                    "affected_components": self._get_affected_pods(policy, cluster_data),
                    "confidence": 0.95
                }
        return None
    
    def missing_service_selector_rule(self, cluster_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Правило: если у сервиса нет подходящих подов"""
        for service in cluster_data.get("services", []):
            matching_pods = self._find_matching_pods(service, cluster_data.get("pods", []))
            if not matching_pods:
                return {
                    "type": "Service",
                    "severity": "medium",
                    "description": f"Service {service.get('name')} не имеет подходящих подов",
                    "fix": "Проверить selector в сервисе и labels в подах",
                    "affected_components": [service.get('name')],
                    "confidence": 0.90
                }
        return None
    
    def dns_configuration_rule(self, cluster_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Правило: проверка DNS конфигурации"""
        coredns_pods = [p for p in cluster_data.get("pods", []) if "coredns" in p.get("name", "")]
        if not coredns_pods:
            return {
                "type": "DNS",
                "severity": "critical",
                "description": "CoreDNS отсутствует в кластере",
                "fix": "Установить или перезапустить CoreDNS",
                "affected_components": ["all pods"],
                "confidence": 1.0
            }
        return None
    
    def port_conflict_rule(self, cluster_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Правило: проверка конфликтов портов"""
        issues = []
        port_usage = {}
        
        for service in cluster_data.get("services", []):
            for port in service.get("ports", []):
                port_key = f"{service.get('namespace', 'default')}:{port}"
                if port_key in port_usage:
                    issues.append({
                        "type": "Port Conflict",
                        "severity": "medium",
                        "description": f"Конфликт портов: {port} используется в {port_usage[port_key]} и {service.get('name')}",
                        "fix": "Изменить порт в одном из сервисов",
                        "affected_components": [port_usage[port_key], service.get('name')],
                        "confidence": 0.85
                    })
                else:
                    port_usage[port_key] = service.get('name')
        
        return issues
    
    def resource_exhaustion_rule(self, cluster_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Правило: проверка исчерпания ресурсов"""
        issues = []
        
        for pod in cluster_data.get("pods", []):
            if pod.get("restarts", 0) > 5:
                issues.append({
                    "type": "Resource Exhaustion",
                    "severity": "high",
                    "description": f"Pod {pod.get('name')} перезапускался {pod.get('restarts')} раз",
                    "fix": "Проверить логи пода и ресурсы",
                    "affected_components": [pod.get('name')],
                    "confidence": 0.80
                })
        
        return issues
    
    def pod_readiness_rule(self, cluster_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Правило: проверка готовности подов"""
        issues = []
        
        for pod in cluster_data.get("pods", []):
            if not pod.get("ready", False) and pod.get("status") == "Running":
                issues.append({
                    "type": "Pod Readiness",
                    "severity": "medium",
                    "description": f"Pod {pod.get('name')} не готов (Running но не Ready)",
                    "fix": "Проверить readiness probe и зависимости",
                    "affected_components": [pod.get('name')],
                    "confidence": 0.75
                })
        
        return issues
    
    def service_endpoint_rule(self, cluster_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Правило: проверка endpoints сервисов"""
        issues = []
        
        for service in cluster_data.get("services", []):
            if service.get("type") == "ClusterIP" and not service.get("endpoints"):
                issues.append({
                    "type": "Service Endpoint",
                    "severity": "medium",
                    "description": f"Service {service.get('name')} не имеет endpoints",
                    "fix": "Проверить selector и поды",
                    "affected_components": [service.get('name')],
                    "confidence": 0.70
                })
        
        return issues
    
    def _get_affected_pods(self, policy: Dict[str, Any], cluster_data: Dict[str, Any]) -> List[str]:
        """Получить список затронутых подов"""
        affected = []
        for pod in cluster_data.get("pods", []):
            if self._pod_matches_selector(pod, policy.get("pod_selector", {})):
                affected.append(pod.get("name"))
        return affected
    
    def _find_matching_pods(self, service: Dict[str, Any], pods: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Найти поды, соответствующие селектору сервиса"""
        matching = []
        selector = service.get("selector", {})
        
        for pod in pods:
            if self._pod_matches_selector(pod, selector):
                matching.append(pod)
        
        return matching
    
    def _pod_matches_selector(self, pod: Dict[str, Any], selector: Dict[str, str]) -> bool:
        """Проверить, соответствует ли под селектору"""
        pod_labels = pod.get("labels", {})
        
        for key, value in selector.items():
            if pod_labels.get(key) != value:
                return False
        
        return True


class NetworkPatternMatcher:
    """Поиск известных паттернов проблем"""
    
    def __init__(self):
        self.patterns = {
            "dns_issues": self.detect_dns_patterns,
            "connectivity_issues": self.detect_connectivity_patterns,
            "performance_issues": self.detect_performance_patterns,
            "security_issues": self.detect_security_patterns,
        }
    
    def detect_dns_patterns(self, cluster_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Ищем известные DNS проблемы"""
        issues = []
        
        # Паттерн 1: CoreDNS не работает
        coredns_pods = [p for p in cluster_data.get("pods", []) if "coredns" in p.get("name", "")]
        if not coredns_pods:
            issues.append({
                "pattern": "missing_coredns",
                "type": "DNS",
                "description": "CoreDNS отсутствует в кластере",
                "severity": "critical",
                "confidence": 1.0
            })
        
        # Паттерн 2: Неправильный DNS сервер
        for pod in cluster_data.get("pods", []):
            if self._has_wrong_dns_server(pod):
                issues.append({
                    "pattern": "wrong_dns_server",
                    "type": "DNS",
                    "description": f"Pod {pod.get('name')} использует неправильный DNS сервер",
                    "severity": "medium",
                    "confidence": 0.80
                })
        
        return issues
    
    def detect_connectivity_patterns(self, cluster_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Ищем паттерны проблем связности"""
        issues = []
        
        # Паттерн: все поды в namespace заблокированы
        blocked_pods = [p for p in cluster_data.get("pods", []) if not p.get("ready", False)]
        if len(blocked_pods) > len(cluster_data.get("pods", [])) * 0.8:
            issues.append({
                "pattern": "massive_connectivity_failure",
                "type": "Connectivity",
                "description": f"Более 80% подов заблокированы ({len(blocked_pods)} из {len(cluster_data.get('pods', []))})",
                "severity": "critical",
                "confidence": 0.90
            })
        
        return issues
    
    def detect_performance_patterns(self, performance_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Ищем паттерны проблем производительности"""
        issues = []
        
        if not performance_data:
            return issues
        
        # Паттерн: высокая латентность
        latencies = [test.get("latency", 0) for test in performance_data.get("connectivity_tests", [])]
        if latencies:
            avg_latency = statistics.mean(latencies)
            if avg_latency > 100:  # 100ms порог
                issues.append({
                    "pattern": "high_latency",
                    "type": "Performance",
                    "description": f"Высокая средняя латентность: {avg_latency:.2f}ms",
                    "severity": "medium",
                    "confidence": 0.85
                })
        
        # Паттерн: потери пакетов
        packet_losses = [test.get("packet_loss", 0) for test in performance_data.get("connectivity_tests", [])]
        if packet_losses:
            avg_loss = statistics.mean(packet_losses)
            if avg_loss > 0.01:  # 1% порог
                issues.append({
                    "pattern": "packet_loss",
                    "type": "Network",
                    "description": f"Высокие потери пакетов: {avg_loss:.2%}",
                    "severity": "high",
                    "confidence": 0.90
                })
        
        return issues
    
    def detect_security_patterns(self, cluster_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Ищем паттерны проблем безопасности"""
        issues = []
        
        # Паттерн: отсутствие NetworkPolicy
        if not cluster_data.get("network_policies"):
            issues.append({
                "pattern": "no_network_policies",
                "type": "Security",
                "description": "В namespace отсутствуют NetworkPolicy",
                "severity": "low",
                "confidence": 0.60
            })
        
        return issues
    
    def _has_wrong_dns_server(self, pod: Dict[str, Any]) -> bool:
        """Проверить, использует ли под неправильный DNS сервер"""
        # Здесь можно добавить логику проверки DNS конфигурации
        # Пока возвращаем False для демонстрации
        return False


class StatisticalAnalyzer:
    """Статистический анализ производительности"""
    
    def analyze_performance(self, performance_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Анализируем производительность статистически"""
        issues = []
        
        if not performance_data:
            return issues
        
        connectivity_tests = performance_data.get("connectivity_tests", [])
        if not connectivity_tests:
            return issues
        
        # Анализ латентности
        latencies = [test.get("latency", 0) for test in connectivity_tests if test.get("latency")]
        if latencies:
            avg_latency = statistics.mean(latencies)
            max_latency = max(latencies)
            std_latency = statistics.stdev(latencies) if len(latencies) > 1 else 0
            
            if avg_latency > 100:
                issues.append({
                    "type": "Performance",
                    "description": f"Высокая средняя латентность: {avg_latency:.2f}ms (max: {max_latency:.2f}ms)",
                    "severity": "medium",
                    "confidence": 0.85,
                    "recommendation": "Проверить сетевую инфраструктуру"
                })
            
            if std_latency > avg_latency * 0.5:  # Высокая вариативность
                issues.append({
                    "type": "Performance",
                    "description": f"Высокая вариативность латентности: σ={std_latency:.2f}ms",
                    "severity": "low",
                    "confidence": 0.70,
                    "recommendation": "Проверить стабильность сети"
                })
        
        # Анализ потерь пакетов
        packet_losses = [test.get("packet_loss", 0) for test in connectivity_tests if test.get("packet_loss") is not None]
        if packet_losses:
            avg_loss = statistics.mean(packet_losses)
            max_loss = max(packet_losses)
            
            if avg_loss > 0.01:  # 1% порог
                issues.append({
                    "type": "Network",
                    "description": f"Высокие потери пакетов: {avg_loss:.2%} (max: {max_loss:.2%})",
                    "severity": "high",
                    "confidence": 0.90,
                    "recommendation": "Проверить сетевую инфраструктуру"
                })
        
        # Анализ успешности соединений
        successful_connections = len([test for test in connectivity_tests if test.get("status") == "success"])
        total_connections = len(connectivity_tests)
        success_rate = successful_connections / total_connections if total_connections > 0 else 0
        
        if success_rate < 0.95:  # 95% порог
            issues.append({
                "type": "Connectivity",
                "description": f"Низкая успешность соединений: {success_rate:.1%} ({successful_connections}/{total_connections})",
                "severity": "high",
                "confidence": 0.95,
                "recommendation": "Проверить NetworkPolicy и DNS"
            })
        
        return issues


class NetworkKnowledgeBase:
    """База знаний о сетевых проблемах"""
    
    def __init__(self):
        self.common_issues = {
            "network_policy_blocking": {
                "symptoms": ["connectivity_failed", "timeout", "connection_refused"],
                "causes": ["deny_all_policy", "missing_ingress_rule", "wrong_selector"],
                "solutions": ["add_ingress_rule", "remove_policy", "update_selector", "check_pod_labels"]
            },
            "dns_resolution_failed": {
                "symptoms": ["nxdomain", "timeout", "servfail"],
                "causes": ["coredns_down", "wrong_dns_server", "service_not_found", "network_issue"],
                "solutions": ["restart_coredns", "fix_dns_config", "create_service", "check_network"]
            },
            "high_latency": {
                "symptoms": ["slow_response", "timeout", "high_rtt"],
                "causes": ["network_congestion", "wrong_affinity", "resource_limits", "dns_slow"],
                "solutions": ["add_affinity", "increase_limits", "optimize_network", "check_dns"]
            },
            "service_unavailable": {
                "symptoms": ["connection_refused", "no_endpoints", "service_unreachable"],
                "causes": ["no_matching_pods", "pods_not_ready", "wrong_selector", "port_mismatch"],
                "solutions": ["check_selector", "fix_pod_labels", "check_pod_health", "verify_ports"]
            }
        }
    
    def find_solution(self, issue_type: str, symptoms: List[str]) -> Optional[Dict[str, Any]]:
        """Находим решение на основе симптомов"""
        if issue_type in self.common_issues:
            issue_info = self.common_issues[issue_type]
            matching_symptoms = set(symptoms) & set(issue_info["symptoms"])
            if matching_symptoms:
                confidence = len(matching_symptoms) / len(issue_info["symptoms"])
                return {
                    "likely_causes": issue_info["causes"],
                    "recommended_solutions": issue_info["solutions"],
                    "confidence": confidence,
                    "matching_symptoms": list(matching_symptoms)
                }
        return None
    
    def get_troubleshooting_steps(self, issue_type: str) -> List[str]:
        """Получить пошаговые инструкции по устранению проблемы"""
        steps_map = {
            "network_policy_blocking": [
                "1. Проверить NetworkPolicy в namespace",
                "2. Убедиться, что есть ingress правила",
                "3. Проверить podSelector в политике",
                "4. Проверить labels на подах",
                "5. Применить исправления"
            ],
            "dns_resolution_failed": [
                "1. Проверить статус CoreDNS подов",
                "2. Проверить /etc/resolv.conf в поде",
                "3. Проверить DNS серверы",
                "4. Проверить сетевую связность",
                "5. Перезапустить CoreDNS при необходимости"
            ],
            "high_latency": [
                "1. Измерить латентность между подами",
                "2. Проверить загрузку узлов",
                "3. Проверить сетевые политики",
                "4. Добавить pod affinity",
                "5. Оптимизировать ресурсы"
            ]
        }
        
        return steps_map.get(issue_type, ["1. Проанализировать логи", "2. Проверить конфигурацию", "3. Применить исправления"])


class LocalAIAnalyzer:
    """Главный класс Local AI анализатора"""
    
    def __init__(self):
        self.rule_engine = NetworkRuleEngine()
        self.pattern_matcher = NetworkPatternMatcher()
        self.statistical_analyzer = StatisticalAnalyzer()
        self.knowledge_base = NetworkKnowledgeBase()
        self.knowledge_extractor = KubernetesKnowledgeExtractor()
        self.extracted_knowledge = {}
    
    def analyze(self, cluster_data: Dict[str, Any], performance_data: Optional[Dict[str, Any]] = None, namespace: str = "default") -> Dict[str, Any]:
        """Главная функция анализа с извлечением знаний из кластера"""
        logger.info("Начинаем Local AI анализ с извлечением знаний")
        
        # 1. Извлекаем знания из кластера
        logger.info("Извлекаем знания из Kubernetes кластера...")
        self.extracted_knowledge = self.knowledge_extractor.extract_cluster_knowledge(namespace)
        
        # 2. Обновляем правила на основе извлеченных знаний
        self._update_rules_from_knowledge()
        
        all_issues = []
        recommendations = []
        
        # 1. Применяем правила
        for rule in self.rule_engine.rules:
            try:
                result = rule(cluster_data)
                if result:
                    if isinstance(result, list):
                        all_issues.extend(result)
                    else:
                        all_issues.append(result)
            except Exception as e:
                logger.error(f"Ошибка в правиле {rule.__name__}: {e}")
        
        # 2. Ищем паттерны
        for pattern_name, pattern_func in self.pattern_matcher.patterns.items():
            try:
                if pattern_name == "performance_issues" and performance_data:
                    pattern_issues = pattern_func(performance_data)
                else:
                    pattern_issues = pattern_func(cluster_data)
                all_issues.extend(pattern_issues)
            except Exception as e:
                logger.error(f"Ошибка в паттерне {pattern_name}: {e}")
        
        # 3. Статистический анализ
        if performance_data:
            try:
                stat_issues = self.statistical_analyzer.analyze_performance(performance_data)
                all_issues.extend(stat_issues)
            except Exception as e:
                logger.error(f"Ошибка в статистическом анализе: {e}")
        
        # 4. Генерируем рекомендации
        for issue in all_issues:
            try:
                issue_type = issue.get("type", "unknown")
                symptoms = [issue.get("description", "")]
                
                solution = self.knowledge_base.find_solution(issue_type, symptoms)
                if solution:
                    recommendations.append({
                        "issue": issue,
                        "solution": solution,
                        "troubleshooting_steps": self.knowledge_base.get_troubleshooting_steps(issue_type)
                    })
            except Exception as e:
                logger.error(f"Ошибка при генерации рекомендации: {e}")
        
        # 5. Генерируем сводку
        summary = self._generate_summary(all_issues)
        
        return {
            "issues": all_issues,
            "recommendations": recommendations,
            "summary": summary,
            "analysis_timestamp": datetime.now().isoformat(),
            "total_issues": len(all_issues),
            "critical_issues": len([i for i in all_issues if i.get("severity") == "critical"]),
            "high_issues": len([i for i in all_issues if i.get("severity") == "high"]),
            "medium_issues": len([i for i in all_issues if i.get("severity") == "medium"]),
            "low_issues": len([i for i in all_issues if i.get("severity") == "low"]),
            "extracted_knowledge": self.extracted_knowledge
        }
    
    def _update_rules_from_knowledge(self):
        """Обновляем правила на основе извлеченных знаний"""
        logger.info("Обновляем правила на основе извлеченных знаний")
        
        # 1. Обновляем правила NetworkPolicy на основе паттернов
        network_patterns = self.extracted_knowledge.get("network_patterns", {})
        policy_patterns = network_patterns.get("network_policy_patterns", {})
        
        # Добавляем динамические правила на основе найденных паттернов
        self._add_dynamic_network_policy_rules(policy_patterns)
        
        # 2. Обновляем правила Service на основе паттернов
        service_patterns = network_patterns.get("service_patterns", {})
        self._add_dynamic_service_rules(service_patterns)
        
        # 3. Обновляем правила Pod на основе паттернов
        pod_patterns = network_patterns.get("pod_network_patterns", {})
        self._add_dynamic_pod_rules(pod_patterns)
        
        # 4. Добавляем правила на основе частых проблем
        common_issues = self.extracted_knowledge.get("common_issues", [])
        self._add_rules_from_common_issues(common_issues)
    
    def _add_dynamic_network_policy_rules(self, policy_patterns: Dict[str, Any]):
        """Добавляем динамические правила NetworkPolicy"""
        # Анализируем блокирующие паттерны
        blocking_patterns = policy_patterns.get("blocking_patterns", [])
        for pattern in blocking_patterns:
            if pattern.get("type") == "deny_all":
                # Добавляем правило для обнаружения deny-all политик
                def create_deny_all_rule(pattern_name):
                    def deny_all_rule(cluster_data):
                        for policy in cluster_data.get("network_policies", []):
                            if policy.get("name") == pattern_name:
                                return {
                                    "type": "NetworkPolicy",
                                    "severity": "high",
                                    "description": f"NetworkPolicy '{pattern_name}' блокирует весь трафик",
                                    "fix": "Добавить ingress/egress правила или удалить политику",
                                    "affected_components": self._get_affected_pods(policy, cluster_data),
                                    "confidence": 0.95,
                                    "source": "extracted_knowledge"
                                }
                        return None
                    return deny_all_rule
                
                # Добавляем правило в движок
                rule_name = f"deny_all_rule_{pattern.get('policy_name', 'unknown')}"
                rule_func = create_deny_all_rule(pattern.get("policy_name"))
                setattr(self.rule_engine, rule_name, rule_func)
                self.rule_engine.rules.append(rule_func)
    
    def _add_dynamic_service_rules(self, service_patterns: Dict[str, Any]):
        """Добавляем динамические правила Service"""
        # Анализируем общие порты
        common_ports = service_patterns.get("common_ports", {})
        for port, count in common_ports.items():
            if count > 1:  # Если порт используется несколькими сервисами
                def create_port_conflict_rule(port_num):
                    def port_conflict_rule(cluster_data):
                        services_using_port = []
                        for service in cluster_data.get("services", []):
                            ports = service.get("spec", {}).get("ports", [])
                            for port_spec in ports:
                                if port_spec.get("port") == port_num:
                                    services_using_port.append(service.get("metadata", {}).get("name"))
                        
                        if len(services_using_port) > 1:
                            return {
                                "type": "Port Conflict",
                                "severity": "medium",
                                "description": f"Порт {port_num} используется несколькими сервисами: {', '.join(services_using_port)}",
                                "fix": "Изменить порт в одном из сервисов",
                                "affected_components": services_using_port,
                                "confidence": 0.80,
                                "source": "extracted_knowledge"
                            }
                        return None
                    return port_conflict_rule
                
                rule_name = f"port_conflict_rule_{port}"
                rule_func = create_port_conflict_rule(port)
                setattr(self.rule_engine, rule_name, rule_func)
                self.rule_engine.rules.append(rule_func)
    
    def _add_dynamic_pod_rules(self, pod_patterns: Dict[str, Any]):
        """Добавляем динамические правила Pod"""
        # Анализируем использование hostNetwork
        host_network_usage = pod_patterns.get("host_network_usage", 0)
        if host_network_usage > 0:
            def host_network_rule(cluster_data):
                host_network_pods = []
                for pod in cluster_data.get("pods", []):
                    if pod.get("spec", {}).get("hostNetwork"):
                        host_network_pods.append(pod.get("metadata", {}).get("name"))
                
                if host_network_pods:
                    return {
                        "type": "Security",
                        "severity": "medium",
                        "description": f"Поды используют hostNetwork: {', '.join(host_network_pods)}",
                        "fix": "Рассмотреть использование pod network вместо hostNetwork",
                        "affected_components": host_network_pods,
                        "confidence": 0.70,
                        "source": "extracted_knowledge"
                    }
                return None
            
            self.rule_engine.rules.append(host_network_rule)
    
    def _add_rules_from_common_issues(self, common_issues: List[Dict[str, Any]]):
        """Добавляем правила на основе частых проблем"""
        # Группируем проблемы по типам
        issue_types = {}
        for issue in common_issues:
            issue_type = issue.get("type", "unknown")
            if issue_type not in issue_types:
                issue_types[issue_type] = []
            issue_types[issue_type].append(issue)
        
        # Создаем правила для частых проблем
        for issue_type, issues in issue_types.items():
            if len(issues) > 2:  # Если проблема встречается часто
                def create_frequent_issue_rule(issue_type_name, issue_list):
                    def frequent_issue_rule(cluster_data):
                        # Логика обнаружения частой проблемы
                        return {
                            "type": f"Frequent {issue_type_name}",
                            "severity": "medium",
                            "description": f"Частая проблема: {issue_type_name} (встречается {len(issue_list)} раз)",
                            "fix": "Проанализировать и устранить причину",
                            "affected_components": [issue.get("source", "unknown") for issue in issue_list],
                            "confidence": 0.75,
                            "source": "extracted_knowledge"
                        }
                    return frequent_issue_rule
                
                rule_name = f"frequent_{issue_type.lower()}_rule"
                rule_func = create_frequent_issue_rule(issue_type, issues)
                setattr(self.rule_engine, rule_name, rule_func)
                self.rule_engine.rules.append(rule_func)
    
    def _generate_summary(self, issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Генерируем сводку анализа"""
        if not issues:
            return {
                "status": "healthy",
                "message": "Проблем с сетью не обнаружено",
                "health_score": 100
            }
        
        # Подсчитываем проблемы по типам
        issue_types = {}
        for issue in issues:
            issue_type = issue.get("type", "unknown")
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        # Подсчитываем проблемы по серьезности
        severity_counts = {}
        for issue in issues:
            severity = issue.get("severity", "unknown")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Вычисляем health score
        total_issues = len(issues)
        critical_issues = severity_counts.get("critical", 0)
        high_issues = severity_counts.get("high", 0)
        medium_issues = severity_counts.get("medium", 0)
        low_issues = severity_counts.get("low", 0)
        
        health_score = max(0, 100 - (critical_issues * 25 + high_issues * 15 + medium_issues * 10 + low_issues * 5))
        
        # Определяем общий статус
        if critical_issues > 0:
            status = "critical"
            message = f"Обнаружены критические проблемы: {critical_issues}"
        elif high_issues > 0:
            status = "warning"
            message = f"Обнаружены серьезные проблемы: {high_issues}"
        elif medium_issues > 0:
            status = "attention"
            message = f"Требуют внимания: {medium_issues} проблем"
        else:
            status = "healthy"
            message = "Сеть работает стабильно"
        
        return {
            "status": status,
            "message": message,
            "health_score": health_score,
            "issue_types": issue_types,
            "severity_breakdown": severity_counts,
            "top_issues": sorted(issues, key=lambda x: {
                "critical": 4, "high": 3, "medium": 2, "low": 1
            }.get(x.get("severity", "low"), 1), reverse=True)[:5]
        }
