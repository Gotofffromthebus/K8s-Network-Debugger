"""
Kubernetes Service - Real integration with Kubernetes API
"""

import json
import subprocess
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class KubernetesService:
    """Service for working with Kubernetes API"""
    
    def __init__(self):
        self.namespace = "default"
        
    def _run_kubectl(self, command: str, timeout: int = 30) -> Optional[str]:
        """Execute kubectl command"""
        try:
            full_command = f"kubectl {command}"
            logger.debug(f"Executing: {full_command}")
            
            result = subprocess.run(
                full_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                return result.stdout.strip()
            else:
                logger.error(f"kubectl error: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error("kubectl command exceeded timeout")
            return None
        except Exception as e:
            logger.error(f"Error executing kubectl: {e}")
            return None
    
    def check_cluster_connection(self) -> Dict[str, Any]:
        """Проверка подключения к кластеру"""
        try:
            # Проверяем доступность кластера
            version_output = self._run_kubectl("version --client -o json")
            cluster_output = self._run_kubectl("cluster-info")
            
            if version_output and cluster_output:
                version_data = json.loads(version_output)
                return {
                    "connected": True,
                    "client_version": version_data.get("clientVersion", {}),
                    "cluster_info": cluster_output,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "connected": False,
                    "error": "Не удается подключиться к кластеру",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            return {
                "connected": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_pods(self, namespace: str = None) -> List[Dict[str, Any]]:
        """Получение списка подов"""
        ns = namespace or self.namespace
        command = f"get pods -n {ns} -o json"
        output = self._run_kubectl(command)
        
        if not output:
            return []
        
        try:
            data = json.loads(output)
            pods = []
            
            for item in data.get("items", []):
                pod = {
                    "name": item["metadata"]["name"],
                    "namespace": item["metadata"]["namespace"],
                    "status": item["status"]["phase"],
                    "ip": item["status"].get("podIP", "N/A"),
                    "node": item["spec"]["nodeName"],
                    "labels": item["metadata"].get("labels", {}),
                    "created": item["metadata"]["creationTimestamp"],
                    "restarts": sum(container.get("restartCount", 0) for container in item["status"].get("containerStatuses", [])),
                    "ready": item["status"].get("conditions", [{}])[-1].get("status") == "True" if item["status"].get("conditions") else False
                }
                pods.append(pod)
            
            logger.info(f"Найдено подов в {ns}: {len(pods)}")
            return pods
            
        except json.JSONDecodeError:
            logger.error("Ошибка парсинга JSON от kubectl")
            return []
    
    def get_services(self, namespace: str = None) -> List[Dict[str, Any]]:
        """Получение списка сервисов"""
        ns = namespace or self.namespace
        command = f"get services -n {ns} -o json"
        output = self._run_kubectl(command)
        
        if not output:
            return []
        
        try:
            data = json.loads(output)
            services = []
            
            for item in data.get("items", []):
                service = {
                    "name": item["metadata"]["name"],
                    "namespace": item["metadata"]["namespace"],
                    "type": item["spec"]["type"],
                    "cluster_ip": item["spec"]["clusterIP"],
                    "external_ip": item["status"].get("loadBalancer", {}).get("ingress", [{}])[0].get("ip", "N/A"),
                    "ports": item["spec"].get("ports", []),
                    "selector": item["spec"].get("selector", {}),
                    "labels": item["metadata"].get("labels", {}),
                    "created": item["metadata"]["creationTimestamp"]
                }
                services.append(service)
            
            logger.info(f"Найдено сервисов в {ns}: {len(services)}")
            return services
            
        except json.JSONDecodeError:
            logger.error("Ошибка парсинга JSON от kubectl")
            return []
    
    def get_network_policies(self, namespace: str = None) -> List[Dict[str, Any]]:
        """Получение NetworkPolicy"""
        ns = namespace or self.namespace
        command = f"get networkpolicies -n {ns} -o json"
        output = self._run_kubectl(command)
        
        if not output:
            return []
        
        try:
            data = json.loads(output)
            policies = []
            
            for item in data.get("items", []):
                policy = {
                    "name": item["metadata"]["name"],
                    "namespace": item["metadata"]["namespace"],
                    "pod_selector": item["spec"].get("podSelector", {}),
                    "ingress_rules": item["spec"].get("ingress", []),
                    "egress_rules": item["spec"].get("egress", []),
                    "policy_types": item["spec"].get("policyTypes", []),
                    "labels": item["metadata"].get("labels", {}),
                    "created": item["metadata"]["creationTimestamp"]
                }
                policies.append(policy)
            
            logger.info(f"Найдено NetworkPolicy в {ns}: {len(policies)}")
            return policies
            
        except json.JSONDecodeError:
            logger.error("Ошибка парсинга JSON от kubectl")
            return []
    
    def get_nodes(self) -> List[Dict[str, Any]]:
        """Получение списка узлов"""
        command = "get nodes -o json"
        output = self._run_kubectl(command)
        
        if not output:
            return []
        
        try:
            data = json.loads(output)
            nodes = []
            
            for item in data.get("items", []):
                node = {
                    "name": item["metadata"]["name"],
                    "status": "Ready" if any(condition["type"] == "Ready" and condition["status"] == "True" 
                                           for condition in item["status"].get("conditions", [])) else "NotReady",
                    "roles": [label.replace("node-role.kubernetes.io/", "") 
                             for label in item["metadata"].get("labels", {}).keys() 
                             if label.startswith("node-role.kubernetes.io/")],
                    "ip": item["status"].get("addresses", [{}])[0].get("address", "N/A"),
                    "os": item["status"].get("nodeInfo", {}).get("operatingSystem", "N/A"),
                    "kernel": item["status"].get("nodeInfo", {}).get("kernelVersion", "N/A"),
                    "container_runtime": item["status"].get("nodeInfo", {}).get("containerRuntimeVersion", "N/A"),
                    "kubelet": item["status"].get("nodeInfo", {}).get("kubeletVersion", "N/A"),
                    "created": item["metadata"]["creationTimestamp"]
                }
                nodes.append(node)
            
            logger.info(f"Найдено узлов: {len(nodes)}")
            return nodes
            
        except json.JSONDecodeError:
            logger.error("Ошибка парсинга JSON от kubectl")
            return []
    
    def test_pod_connectivity(self, source_pod: str, target_pod: str, namespace: str = None) -> Dict[str, Any]:
        """Тест связности между подами"""
        ns = namespace or self.namespace
        
        # Получаем IP целевого пода
        target_ip = None
        pods = self.get_pods(ns)
        for pod in pods:
            if pod["name"] == target_pod:
                target_ip = pod["ip"]
                break
        
        if not target_ip or target_ip == "N/A":
            return {
                "source": source_pod,
                "target": target_pod,
                "status": "ERROR",
                "error": f"Pod {target_pod} not found or no IP"
            }
        
        # Тестируем ping
        ping_command = f"exec -n {ns} {source_pod} -- ping -c 3 -W 5 {target_ip}"
        ping_result = self._run_kubectl(ping_command, timeout=10)
        
        # Тестируем curl (если доступен)
        curl_command = f"exec -n {ns} {source_pod} -- curl -s -o /dev/null -w '%{{http_code}}' --connect-timeout 5 --max-time 10 http://{target_ip}:8080"
        curl_result = self._run_kubectl(curl_command, timeout=15)
        
        result = {
            "source": source_pod,
            "target": target_pod,
            "target_ip": target_ip,
            "ping": "OK" if ping_result and "3 packets transmitted" in ping_result else "FAILED",
            "http": "OK" if curl_result and curl_result == "200" else "FAILED",
            "ping_output": ping_result,
            "curl_output": curl_result,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Тест связности {source_pod} -> {target_pod}: ping={result['ping']}, http={result['http']}")
        return result
    
    def test_dns_resolution(self, pod_name: str, fqdn: str, namespace: str = None) -> Dict[str, Any]:
        """Тест DNS разрешения"""
        ns = namespace or self.namespace
        
        # Тестируем nslookup
        dns_command = f"exec -n {ns} {pod_name} -- nslookup {fqdn}"
        dns_result = self._run_kubectl(dns_command, timeout=10)
        
        return {
            "pod": pod_name,
            "fqdn": fqdn,
            "resolved": "OK" if dns_result and "Address:" in dns_result else "FAILED",
            "output": dns_result,
            "timestamp": datetime.now().isoformat()
        }
    
    def apply_yaml(self, yaml_content: str) -> Dict[str, Any]:
        """Применение YAML конфигурации"""
        try:
            # Создаем временный файл
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
                f.write(yaml_content)
                temp_file = f.name
            
            # Применяем YAML
            command = f"apply -f {temp_file}"
            result = self._run_kubectl(command)
            
            # Удаляем временный файл
            import os
            os.unlink(temp_file)
            
            return {
                "success": result is not None,
                "output": result,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_namespaces(self) -> List[Dict[str, Any]]:
        """Получение списка namespace"""
        command = "get namespaces -o json"
        output = self._run_kubectl(command)
        
        if not output:
            return []
        
        try:
            data = json.loads(output)
            namespaces = []
            
            for item in data.get("items", []):
                namespace = {
                    "name": item["metadata"]["name"],
                    "status": item["status"]["phase"],
                    "labels": item["metadata"].get("labels", {}),
                    "created": item["metadata"]["creationTimestamp"]
                }
                namespaces.append(namespace)
            
            return namespaces
            
        except json.JSONDecodeError:
            logger.error("Ошибка парсинга JSON от kubectl")
            return []

