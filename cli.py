#!/usr/bin/env python3
"""
K8s Network Debugger - Real CLI
Real CLI with Kubernetes API integration
"""

import json
import sys
import argparse
import logging
from datetime import datetime
from typing import Dict, List, Any

# Add backend path
sys.path.append('.')

from backend.services.kubernetes_service import KubernetesService
from backend.services.network_analyzer import NetworkAnalyzer

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class RealKNDCLI:
    """Real CLI for K8s Network Debugger"""
    
    def __init__(self):
        self.k8s_service = KubernetesService()
        self.analyzer = NetworkAnalyzer()
        
    def check_connection(self) -> bool:
        """Check cluster connection"""
        logger.info("Checking connection to Kubernetes cluster...")
        
        connection_info = self.k8s_service.check_cluster_connection()
        
        if connection_info["connected"]:
            print("✅ Cluster connection established")
            print(f"   Client Version: {connection_info['client_version'].get('gitVersion', 'N/A')}")
            return True
        else:
            print("❌ Cannot connect to cluster")
            print(f"   Error: {connection_info.get('error', 'Unknown error')}")
            print("\n💡 Make sure that:")
            print("   • kubectl is configured and available")
            print("   • You are connected to a cluster")
            print("   • You have access rights")
            return False
    
    def analyze_namespace(self, namespace: str, output_format: str = "text") -> Dict[str, Any]:
        """Comprehensive namespace analysis with Local AI"""
        logger.info(f"Running comprehensive analysis for namespace: {namespace}")
        
        try:
            analysis = self.analyzer.comprehensive_analysis(namespace)
            
            if output_format == "json":
                return analysis
            
            self._print_comprehensive_analysis(analysis)
            return analysis
            
        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            return {"error": str(e)}
    
    def _print_comprehensive_analysis(self, analysis: Dict[str, Any]):
        """Print comprehensive analysis"""
        print("\n" + "="*80)
        print("🧠 COMPREHENSIVE NETWORK ANALYSIS WITH LOCAL AI")
        print("="*80)
        
        # Main information
        summary = analysis.get("summary", {})
        print(f"📋 Namespace: {analysis.get('namespace', 'unknown')}")
        print(f"⏰ Analysis Time: {analysis.get('timestamp', 'unknown')}")
        print(f"🎯 Health Score: {summary.get('health_score', 0)}/100")
        print(f"📊 Status: {summary.get('status', 'unknown')}")
        print()
        
        # Resource statistics
        print("📈 RESOURCE STATISTICS:")
        print(f"  • Total Pods: {summary.get('total_pods', 0)}")
        print(f"  • Total Services: {summary.get('total_services', 0)}")
        print(f"  • NetworkPolicy: {summary.get('total_network_policies', 0)}")
        print(f"  • Total Issues: {summary.get('total_issues', 0)}")
        print()
        
        # AI analysis
        ai_analysis = analysis.get("ai_analysis", {})
        if ai_analysis:
            print("🤖 LOCAL AI ANALYSIS:")
            ai_summary = ai_analysis.get("summary", {})
            print(f"  • Status: {ai_summary.get('status', 'unknown')}")
            print(f"  • Message: {ai_summary.get('message', 'N/A')}")
            print(f"  • Health Score: {ai_summary.get('health_score', 0)}/100")
            print()
            
            # Issues by severity
            severity_breakdown = ai_summary.get("severity_breakdown", {})
            if severity_breakdown:
                print("⚠️ ISSUES BY SEVERITY:")
                for severity, count in severity_breakdown.items():
                    icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵"}.get(severity, "⚪")
                    print(f"  {icon} {severity.capitalize()}: {count}")
                print()
            
            # Top issues
            top_issues = ai_summary.get("top_issues", [])
            if top_issues:
                print("🔝 TOP-5 ISSUES:")
                for i, issue in enumerate(top_issues[:5], 1):
                    severity_icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵"}.get(issue.get("severity", "low"), "⚪")
                    print(f"  {i}. {severity_icon} {issue.get('type', 'Unknown')}: {issue.get('description', 'N/A')}")
                print()
        
        # Performance
        performance_data = analysis.get("performance_data", {})
        if performance_data:
            print("⚡ PERFORMANCE TESTS:")
            performance_report = performance_data.get("performance_report", {})
            if performance_report:
                stats = performance_report.get("statistics", {})
                print(f"  • Total Tests: {stats.get('total_tests', 0)}")
                print(f"  • Successful: {stats.get('successful_tests', 0)}")
                print(f"  • Success Rate: {stats.get('success_rate', 0):.1%}")
                
                latency = stats.get("latency", {})
                if latency.get("avg"):
                    print(f"  • Average Latency: {latency['avg']:.2f}ms")
                
                packet_loss = stats.get("packet_loss", {})
                if packet_loss.get("avg"):
                    print(f"  • Packet Loss: {packet_loss['avg']:.2%}")
            print()
        
        # Recommendations
        recommendations = ai_analysis.get("recommendations", [])
        if recommendations:
            print("💡 AI RECOMMENDATIONS:")
            for i, rec in enumerate(recommendations[:3], 1):
                issue = rec.get("issue", {})
                solution = rec.get("solution", {})
                print(f"  {i}. {issue.get('type', 'Unknown')}: {issue.get('description', 'N/A')}")
                print(f"     Confidence: {solution.get('confidence', 0):.1%}")
                if solution.get("recommended_solutions"):
                    print(f"     Solutions: {', '.join(solution['recommended_solutions'][:2])}")
                print()
        
        print("="*80)
    
    def _print_analysis_report(self, analysis: Dict[str, Any]):
        """Print analysis report"""
        print("\n" + "="*80)
        print("📊 NETWORK ANALYSIS REPORT")
        print("="*80)
        
        print(f"Namespace: {analysis['namespace']}")
        print(f"Analysis Time: {analysis['timestamp']}")
        print()
        
        # Statistics
        stats = analysis["statistics"]
        print("📈 STATISTICS:")
        print(f"  • Total Pods: {stats['total_pods']}")
        print(f"  • Healthy Pods: {stats['healthy_pods']}")
        print(f"  • Total Services: {stats['total_services']}")
        print(f"  • NetworkPolicy: {stats['total_policies']}")
        print(f"  • Total Issues: {stats['total_issues']}")
        print(f"    - Critical: {stats['critical_issues']}")
        print(f"    - High: {stats['high_issues']}")
        print(f"    - Medium: {stats['medium_issues']}")
        print(f"    - Low: {stats['low_issues']}")
        print()
        
        # Pods
        if analysis["pods"]:
            print("🟢 PODS:")
            for pod in analysis["pods"]:
                status_emoji = "✅" if pod["status"] == "Running" else "❌"
                print(f"  • {pod['name']} - {status_emoji} {pod['status']}")
            print()
        
        # Services
        if analysis["services"]:
            print("🔵 SERVICES:")
            for service in analysis["services"]:
                print(f"  • {service['name']} - {service['type']} (IP: {service['cluster_ip']})")
            print()
        
        # DNS analysis
        if analysis["dns_analysis"]:
            print("🌐 DNS ANALYSIS:")
            for fqdn, result in analysis["dns_analysis"].items():
                status_emoji = "✅" if result["resolved"] == "OK" else "❌"
                print(f"  • {fqdn} - {status_emoji} {result['resolved']}")
            print()
        
        # Connectivity tests
        if analysis["connectivity_tests"]:
            print("🔗 CONNECTIVITY TESTS:")
            for test in analysis["connectivity_tests"]:
                ping_emoji = "✅" if test["ping"] == "OK" else "❌"
                http_emoji = "✅" if test["http"] == "OK" else "❌"
                print(f"  • {test['source']} -> {test['target']}: Ping {ping_emoji}, HTTP {http_emoji}")
            print()
        
        # Issues
        if analysis["issues"]:
            print("❌ FOUND ISSUES:")
            for i, issue in enumerate(analysis["issues"], 1):
                severity_emoji = {
                    "critical": "🔴",
                    "high": "🟠", 
                    "medium": "🟡",
                    "low": "🔵"
                }.get(issue["severity"], "⚪")
                
                print(f"  {i}. {severity_emoji} {issue['type']}: {issue['description']}")
                print(f"     Affected Components: {', '.join(issue['affected_components'])}")
                if issue.get("recommendations"):
                    print(f"     Recommendations: {', '.join(issue['recommendations'][:2])}")
            print()
        else:
            print("✅ NO ISSUES FOUND!")
            print()
        
        print("="*80)
    
    def list_pods(self, namespace: str, output_format: str = "text"):
        """List pods"""
        pods = self.k8s_service.get_pods(namespace)
        
        if output_format == "json":
            print(json.dumps(pods, indent=2, ensure_ascii=False))
        else:
            print(f"\n🟢 PODS IN NAMESPACE {namespace.upper()}:")
            if not pods:
                print("  No pods found")
                return
            
            for pod in pods:
                status_emoji = "✅" if pod["status"] == "Running" else "❌"
                print(f"  • {pod['name']} - {status_emoji} {pod['status']}")
    
    def list_services(self, namespace: str, output_format: str = "text"):
        """List services"""
        services = self.k8s_service.get_services(namespace)
        
        if output_format == "json":
            print(json.dumps(services, indent=2, ensure_ascii=False))
        else:
            print(f"\n🔵 SERVICES IN NAMESPACE {namespace.upper()}:")
            if not services:
                print("  No services found")
                return
            
            for service in services:
                print(f"  • {service['name']} - {service['type']} (IP: {service['cluster_ip']})")
    
    def list_policies(self, namespace: str, output_format: str = "text"):
        """List NetworkPolicy"""
        policies = self.k8s_service.get_network_policies(namespace)
        
        if output_format == "json":
            print(json.dumps(policies, indent=2, ensure_ascii=False))
        else:
            print(f"\n🛡️ NETWORK POLICY IN NAMESPACE {namespace.upper()}:")
            if not policies:
                print("  No NetworkPolicy found")
                return
            
            for policy in policies:
                print(f"  • {policy['name']}")
    
    def test_connectivity(self, source_pod: str, target_pod: str, namespace: str):
        """Test connectivity between pods"""
        print(f"\n🔗 Testing connectivity: {source_pod} -> {target_pod}")
        
        result = self.k8s_service.test_pod_connectivity(source_pod, target_pod, namespace)
        
        if result["success"]:
            print("✅ Connectivity test successful")
            print(f"   Latency: {result.get('latency', 'N/A')}ms")
        else:
            print("❌ Connectivity test failed")
            print(f"   Error: {result.get('error', 'Unknown error')}")
    
    def get_recommendations(self, namespace: str):
        """Get recommendations"""
        print(f"\n🤖 Generating recommendations for {namespace}...")
        
        analysis = self.analyzer.analyze_namespace(namespace)
        recommendations = analysis.get("recommendations", [])
        
        if not recommendations:
            print("  No recommendations found")
            return
        
        print(f"\n💡 RECOMMENDATIONS:")
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec['type']}: {rec['description']}")
            if rec.get("recommendations"):
                print(f"     Solutions: {', '.join(rec['recommendations'][:2])}")
            print()

def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(description="K8s Network Debugger CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Check command
    subparsers.add_parser("check", help="Check cluster connection")
    
    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze namespace")
    analyze_parser.add_argument("-n", "--namespace", default="default", help="Namespace to analyze")
    analyze_parser.add_argument("-f", "--format", choices=["text", "json"], default="text", help="Output format")
    
    # List commands
    pods_parser = subparsers.add_parser("pods", help="List pods")
    pods_parser.add_argument("-n", "--namespace", default="default", help="Namespace")
    pods_parser.add_argument("-f", "--format", choices=["text", "json"], default="text", help="Output format")
    
    services_parser = subparsers.add_parser("services", help="List services")
    services_parser.add_argument("-n", "--namespace", default="default", help="Namespace")
    services_parser.add_argument("-f", "--format", choices=["text", "json"], default="text", help="Output format")
    
    policies_parser = subparsers.add_parser("policies", help="List NetworkPolicy")
    policies_parser.add_argument("-n", "--namespace", default="default", help="Namespace")
    policies_parser.add_argument("-f", "--format", choices=["text", "json"], default="text", help="Output format")
    
    # Test connectivity
    test_parser = subparsers.add_parser("test", help="Test connectivity")
    test_parser.add_argument("source_pod", help="Source pod name")
    test_parser.add_argument("target_pod", help="Target pod name")
    test_parser.add_argument("-n", "--namespace", default="default", help="Namespace")
    
    # Recommendations
    rec_parser = subparsers.add_parser("recommendations", help="Get recommendations")
    rec_parser.add_argument("-n", "--namespace", default="default", help="Namespace")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = RealKNDCLI()
    
    try:
        if args.command == "check":
            cli.check_connection()
        
        elif args.command == "analyze":
            cli.analyze_namespace(args.namespace, args.format)
        
        elif args.command == "pods":
            cli.list_pods(args.namespace, args.format)
        
        elif args.command == "services":
            cli.list_services(args.namespace, args.format)
        
        elif args.command == "policies":
            cli.list_policies(args.namespace, args.format)
        
        elif args.command == "test":
            cli.test_connectivity(args.source_pod, args.target_pod, args.namespace)
        
        elif args.command == "recommendations":
            cli.get_recommendations(args.namespace)
    
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()