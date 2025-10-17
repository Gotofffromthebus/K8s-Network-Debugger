"""
Performance Tester - Тестирование производительности сети
"""

import logging
import subprocess
import time
import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class PerformanceTester:
    """Тестер производительности сети"""
    
    def __init__(self):
        self.timeout = 30
        self.ping_count = 5
        self.http_timeout = 10
    
    def test_connectivity(self, source_pod: str, target_service: str, namespace: str = "default") -> Dict[str, Any]:
        """Тестируем связность и производительность"""
        logger.info(f"Тестируем связность {source_pod} -> {target_service}")
        
        results = {
            "source_pod": source_pod,
            "target_service": target_service,
            "namespace": namespace,
            "timestamp": datetime.now().isoformat(),
            "ping": self._ping_test(source_pod, target_service, namespace),
            "http_latency": self._http_latency_test(source_pod, target_service, namespace),
            "dns_resolution": self._dns_test(source_pod, target_service, namespace),
            "bandwidth": self._bandwidth_test(source_pod, target_service, namespace)
        }
        
        # Определяем общий статус
        results["overall_status"] = self._determine_overall_status(results)
        
        return results
    
    def _ping_test(self, source_pod: str, target_service: str, namespace: str) -> Dict[str, Any]:
        """Ping тест"""
        try:
            # Получаем IP сервиса
            service_ip = self._get_service_ip(target_service, namespace)
            if not service_ip:
                return {
                    "status": "failed",
                    "error": "Не удалось получить IP сервиса",
                    "latency": None,
                    "packet_loss": None
                }
            
            # Выполняем ping
            ping_command = f"kubectl exec -n {namespace} {source_pod} -- ping -c {self.ping_count} -W 1 {service_ip}"
            result = subprocess.run(
                ping_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode == 0:
                # Парсим результаты ping
                latency, packet_loss = self._parse_ping_output(result.stdout)
                return {
                    "status": "success",
                    "latency": latency,
                    "packet_loss": packet_loss,
                    "raw_output": result.stdout
                }
            else:
                return {
                    "status": "failed",
                    "error": result.stderr,
                    "latency": None,
                    "packet_loss": None
                }
                
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "error": "Ping тест превысил время ожидания",
                "latency": None,
                "packet_loss": None
            }
        except Exception as e:
            logger.error(f"Ошибка ping теста: {e}")
            return {
                "status": "error",
                "error": str(e),
                "latency": None,
                "packet_loss": None
            }
    
    def _http_latency_test(self, source_pod: str, target_service: str, namespace: str) -> Dict[str, Any]:
        """HTTP latency тест"""
        try:
            # Получаем порт сервиса
            service_port = self._get_service_port(target_service, namespace)
            if not service_port:
                return {
                    "status": "skipped",
                    "error": "Не удалось определить порт сервиса",
                    "latency": None
                }
            
            # Выполняем HTTP запрос с измерением времени
            http_command = f"kubectl exec -n {namespace} {source_pod} -- curl -w '%{{time_total}}' -o /dev/null -s --max-time {self.http_timeout} http://{target_service}:{service_port}/"
            result = subprocess.run(
                http_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode == 0:
                try:
                    latency = float(result.stdout.strip()) * 1000  # Конвертируем в миллисекунды
                    return {
                        "status": "success",
                        "latency": latency,
                        "raw_output": result.stdout
                    }
                except ValueError:
                    return {
                        "status": "failed",
                        "error": "Не удалось распарсить время ответа",
                        "latency": None
                    }
            else:
                return {
                    "status": "failed",
                    "error": result.stderr,
                    "latency": None
                }
                
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "error": "HTTP тест превысил время ожидания",
                "latency": None
            }
        except Exception as e:
            logger.error(f"Ошибка HTTP теста: {e}")
            return {
                "status": "error",
                "error": str(e),
                "latency": None
            }
    
    def _dns_test(self, source_pod: str, target_service: str, namespace: str) -> Dict[str, Any]:
        """DNS resolution тест"""
        try:
            # Тестируем разрешение DNS
            dns_command = f"kubectl exec -n {namespace} {source_pod} -- nslookup {target_service}"
            result = subprocess.run(
                dns_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode == 0:
                # Парсим время разрешения DNS
                resolution_time = self._parse_dns_time(result.stdout)
                return {
                    "status": "success",
                    "resolution_time": resolution_time,
                    "raw_output": result.stdout
                }
            else:
                return {
                    "status": "failed",
                    "error": result.stderr,
                    "resolution_time": None
                }
                
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "error": "DNS тест превысил время ожидания",
                "resolution_time": None
            }
        except Exception as e:
            logger.error(f"Ошибка DNS теста: {e}")
            return {
                "status": "error",
                "error": str(e),
                "resolution_time": None
            }
    
    def _bandwidth_test(self, source_pod: str, target_service: str, namespace: str) -> Dict[str, Any]:
        """Bandwidth тест (если доступен iperf)"""
        try:
            # Проверяем, доступен ли iperf
            if not self._has_iperf(source_pod, namespace):
                return {
                    "status": "skipped",
                    "error": "iperf не доступен",
                    "bandwidth": None
                }
            
            # Запускаем iperf сервер на целевом сервисе
            server_command = f"kubectl exec -n {namespace} {target_service} -- iperf -s -p 5001"
            server_process = subprocess.Popen(
                server_command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Ждем запуска сервера
            time.sleep(2)
            
            # Запускаем iperf клиент
            client_command = f"kubectl exec -n {namespace} {source_pod} -- iperf -c {target_service} -p 5001 -t 10"
            result = subprocess.run(
                client_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            # Останавливаем сервер
            server_process.terminate()
            
            if result.returncode == 0:
                bandwidth = self._parse_iperf_output(result.stdout)
                return {
                    "status": "success",
                    "bandwidth": bandwidth,
                    "raw_output": result.stdout
                }
            else:
                return {
                    "status": "failed",
                    "error": result.stderr,
                    "bandwidth": None
                }
                
        except Exception as e:
            logger.error(f"Ошибка bandwidth теста: {e}")
            return {
                "status": "error",
                "error": str(e),
                "bandwidth": None
            }
    
    def _get_service_ip(self, service_name: str, namespace: str) -> Optional[str]:
        """Получить IP сервиса"""
        try:
            command = f"kubectl get service {service_name} -n {namespace} -o jsonpath='{{.spec.clusterIP}}'"
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                return result.stdout.strip()
            else:
                return None
                
        except Exception as e:
            logger.error(f"Ошибка получения IP сервиса: {e}")
            return None
    
    def _get_service_port(self, service_name: str, namespace: str) -> Optional[str]:
        """Получить порт сервиса"""
        try:
            command = f"kubectl get service {service_name} -n {namespace} -o jsonpath='{{.spec.ports[0].port}}'"
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                return result.stdout.strip()
            else:
                return None
                
        except Exception as e:
            logger.error(f"Ошибка получения порта сервиса: {e}")
            return None
    
    def _parse_ping_output(self, output: str) -> Tuple[Optional[float], Optional[float]]:
        """Парсим вывод ping"""
        try:
            # Ищем строку с статистикой
            lines = output.split('\n')
            for line in lines:
                if 'rtt min/avg/max/mdev' in line:
                    # Извлекаем среднее значение
                    match = re.search(r'rtt min/avg/max/mdev = [\d.]+/([\d.]+)/[\d.]+/[\d.]+ ms', line)
                    if match:
                        avg_latency = float(match.group(1))
                    else:
                        avg_latency = None
                elif 'packet loss' in line:
                    # Извлекаем потери пакетов
                    match = re.search(r'(\d+)% packet loss', line)
                    if match:
                        packet_loss = float(match.group(1)) / 100
                    else:
                        packet_loss = None
            
            return avg_latency, packet_loss
            
        except Exception as e:
            logger.error(f"Ошибка парсинга ping: {e}")
            return None, None
    
    def _parse_dns_time(self, output: str) -> Optional[float]:
        """Парсим время DNS разрешения"""
        try:
            # Ищем время выполнения
            lines = output.split('\n')
            for line in lines:
                if 'time=' in line:
                    match = re.search(r'time=(\d+)ms', line)
                    if match:
                        return float(match.group(1))
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка парсинга DNS времени: {e}")
            return None
    
    def _parse_iperf_output(self, output: str) -> Optional[float]:
        """Парсим вывод iperf"""
        try:
            # Ищем строку с bandwidth
            lines = output.split('\n')
            for line in lines:
                if 'Mbits/sec' in line:
                    match = re.search(r'([\d.]+) Mbits/sec', line)
                    if match:
                        return float(match.group(1))
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка парсинга iperf: {e}")
            return None
    
    def _has_iperf(self, pod_name: str, namespace: str) -> bool:
        """Проверяем, доступен ли iperf в поде"""
        try:
            command = f"kubectl exec -n {namespace} {pod_name} -- which iperf"
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            return result.returncode == 0
            
        except Exception as e:
            logger.error(f"Ошибка проверки iperf: {e}")
            return False
    
    def _determine_overall_status(self, results: Dict[str, Any]) -> str:
        """Определяем общий статус тестов"""
        statuses = []
        
        # Проверяем ping
        if results["ping"]["status"] == "success":
            statuses.append("ping_ok")
        elif results["ping"]["status"] == "failed":
            statuses.append("ping_failed")
        
        # Проверяем HTTP
        if results["http_latency"]["status"] == "success":
            statuses.append("http_ok")
        elif results["http_latency"]["status"] == "failed":
            statuses.append("http_failed")
        
        # Проверяем DNS
        if results["dns_resolution"]["status"] == "success":
            statuses.append("dns_ok")
        elif results["dns_resolution"]["status"] == "failed":
            statuses.append("dns_failed")
        
        # Определяем общий статус
        if "ping_failed" in statuses or "http_failed" in statuses:
            return "failed"
        elif "dns_failed" in statuses:
            return "dns_issues"
        elif all(status.endswith("_ok") for status in statuses):
            return "success"
        else:
            return "partial"
    
    def batch_test_connectivity(self, test_pairs: List[Tuple[str, str]], namespace: str = "default") -> List[Dict[str, Any]]:
        """Пакетное тестирование связности"""
        results = []
        
        for source_pod, target_service in test_pairs:
            try:
                result = self.test_connectivity(source_pod, target_service, namespace)
                results.append(result)
            except Exception as e:
                logger.error(f"Ошибка тестирования {source_pod} -> {target_service}: {e}")
                results.append({
                    "source_pod": source_pod,
                    "target_service": target_service,
                    "namespace": namespace,
                    "timestamp": datetime.now().isoformat(),
                    "overall_status": "error",
                    "error": str(e)
                })
        
        return results
    
    def generate_performance_report(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Генерируем отчет о производительности"""
        if not results:
            return {
                "summary": "Нет данных для анализа",
                "statistics": {},
                "recommendations": []
            }
        
        # Собираем статистику
        successful_tests = [r for r in results if r.get("overall_status") == "success"]
        failed_tests = [r for r in results if r.get("overall_status") == "failed"]
        
        # Статистика латентности
        latencies = []
        for result in results:
            if result.get("ping", {}).get("latency"):
                latencies.append(result["ping"]["latency"])
            if result.get("http_latency", {}).get("latency"):
                latencies.append(result["http_latency"]["latency"])
        
        # Статистика потерь пакетов
        packet_losses = []
        for result in results:
            if result.get("ping", {}).get("packet_loss") is not None:
                packet_losses.append(result["ping"]["packet_loss"])
        
        # Статистика DNS
        dns_times = []
        for result in results:
            if result.get("dns_resolution", {}).get("resolution_time"):
                dns_times.append(result["dns_resolution"]["resolution_time"])
        
        statistics = {
            "total_tests": len(results),
            "successful_tests": len(successful_tests),
            "failed_tests": len(failed_tests),
            "success_rate": len(successful_tests) / len(results) if results else 0,
            "latency": {
                "min": min(latencies) if latencies else None,
                "max": max(latencies) if latencies else None,
                "avg": sum(latencies) / len(latencies) if latencies else None
            },
            "packet_loss": {
                "min": min(packet_losses) if packet_losses else None,
                "max": max(packet_losses) if packet_losses else None,
                "avg": sum(packet_losses) / len(packet_losses) if packet_losses else None
            },
            "dns_resolution": {
                "min": min(dns_times) if dns_times else None,
                "max": max(dns_times) if dns_times else None,
                "avg": sum(dns_times) / len(dns_times) if dns_times else None
            }
        }
        
        # Генерируем рекомендации
        recommendations = []
        
        if statistics["success_rate"] < 0.95:
            recommendations.append({
                "type": "connectivity",
                "description": f"Низкая успешность соединений: {statistics['success_rate']:.1%}",
                "priority": "high"
            })
        
        if statistics["latency"]["avg"] and statistics["latency"]["avg"] > 100:
            recommendations.append({
                "type": "performance",
                "description": f"Высокая средняя латентность: {statistics['latency']['avg']:.2f}ms",
                "priority": "medium"
            })
        
        if statistics["packet_loss"]["avg"] and statistics["packet_loss"]["avg"] > 0.01:
            recommendations.append({
                "type": "network",
                "description": f"Высокие потери пакетов: {statistics['packet_loss']['avg']:.2%}",
                "priority": "high"
            })
        
        return {
            "summary": f"Протестировано {len(results)} соединений, успешно: {len(successful_tests)}",
            "statistics": statistics,
            "recommendations": recommendations,
            "detailed_results": results
        }
