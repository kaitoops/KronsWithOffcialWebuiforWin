#!/usr/bin/env python3
"""
WebUI 错误追踪器
专门用于捕获和分析WebUI崩溃的具体原因
"""

import os
import sys
import time
import json
import signal
import threading
import traceback
import subprocess
import psutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class WebUIErrorTracker:
    def __init__(self, log_dir: str = "error_logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.tracking_active = False
        self.process = None
        self.error_log = []
        self.memory_log = []
        self.start_time = None
        
    def start_tracking(self, port: int = 7070, timeout: int = 120):
        """开始错误追踪"""
        print(f"🔍 开始WebUI错误追踪，端口: {port}, 超时: {timeout}秒")
        
        # 清理端口
        self.cleanup_port(port)
        
        # 启动监控线程
        self.tracking_active = True
        monitor_thread = threading.Thread(target=self.monitor_process)
        memory_thread = threading.Thread(target=self.monitor_memory)
        
        # 启动WebUI进程
        try:
            self.process = subprocess.Popen([
                sys.executable, "app.py"
            ], cwd="webui", stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            self.start_time = time.time()
            print(f"✅ WebUI进程已启动，PID: {self.process.pid}")
            
            # 启动监控线程
            monitor_thread.start()
            memory_thread.start()
            
            # 等待进程结束或超时
            try:
                return_code = self.process.wait(timeout=timeout)
                print(f"进程结束，返回码: {return_code}")
            except subprocess.TimeoutExpired:
                print(f"⏰ 超时 ({timeout}秒)，终止进程")
                self.process.terminate()
                time.sleep(3)
                if self.process.poll() is None:
                    self.process.kill()
                    
        except Exception as e:
            print(f"❌ 启动进程时出错: {e}")
            self.tracking_active = False
            return
            
        finally:
            self.tracking_active = False
            monitor_thread.join(timeout=5)
            memory_thread.join(timeout=5)
            
        # 分析结果
        self.analyze_results()
        
    def cleanup_port(self, port: int):
        """清理端口占用"""
        print(f"🧹 清理端口 {port}...")
        for conn in psutil.net_connections():
            if conn.laddr.port == port and conn.pid:
                try:
                    process = psutil.Process(conn.pid)
                    if process.name().lower() in ['python.exe', 'python']:
                        process.terminate()
                        print(f"已终止Python进程 {conn.pid}")
                        time.sleep(2)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
                    
    def monitor_process(self):
        """监控进程输出"""
        print("📊 开始监控进程输出...")
        
        while self.tracking_active and self.process:
            try:
                # 读取标准输出
                stdout_line = self.process.stdout.readline()
                if stdout_line:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    log_entry = {
                        "type": "stdout",
                        "timestamp": timestamp,
                        "content": stdout_line.strip()
                    }
                    self.error_log.append(log_entry)
                    print(f"[STDOUT] {timestamp}: {stdout_line.strip()}")
                    
                # 读取错误输出
                stderr_line = self.process.stderr.readline()
                if stderr_line:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    log_entry = {
                        "type": "stderr",
                        "timestamp": timestamp,
                        "content": stderr_line.strip()
                    }
                    self.error_log.append(log_entry)
                    print(f"[STDERR] {timestamp}: {stderr_line.strip()}")
                    
            except Exception as e:
                print(f"监控线程错误: {e}")
                break
                
            time.sleep(0.1)
            
    def monitor_memory(self):
        """监控内存使用"""
        print("💾 开始监控内存使用...")
        
        while self.tracking_active and self.process:
            try:
                if self.process.poll() is None:  # 进程还在运行
                    process = psutil.Process(self.process.pid)
                    memory_info = process.memory_info()
                    
                    memory_data = {
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "rss": memory_info.rss // (1024*1024),  # MB
                        "vms": memory_info.vms // (1024*1024),  # MB
                        "percent": process.memory_percent()
                    }
                    self.memory_log.append(memory_data)
                    
                    # 如果内存使用过高，记录下来
                    if memory_data["rss"] > 2000:  # 超过2GB
                        print(f"⚠️  内存使用过高: {memory_data['rss']}MB")
                        
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                break
            except Exception as e:
                print(f"内存监控错误: {e}")
                break
                
            time.sleep(1)
            
    def analyze_results(self):
        """分析追踪结果"""
        print("\n🔍 分析追踪结果...")
        
        # 保存原始日志
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.log_dir / f"error_tracking_{timestamp}.json"
        
        tracking_data = {
            "timestamp": timestamp,
            "start_time": self.start_time,
            "duration": time.time() - self.start_time if self.start_time else 0,
            "error_log": self.error_log,
            "memory_log": self.memory_log,
            "analysis": self.perform_error_analysis()
        }
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(tracking_data, f, indent=2, ensure_ascii=False)
            
        print(f"📄 追踪日志已保存: {log_file}")
        
        # 生成分析报告
        report = self.generate_error_report(tracking_data)
        report_file = self.log_dir / f"error_report_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
            
        print(f"📋 分析报告已保存: {report_file}")
        print("\n" + report)
        
    def perform_error_analysis(self) -> Dict:
        """执行错误分析"""
        analysis = {
            "crash_type": "unknown",
            "error_patterns": [],
            "memory_analysis": {},
            "suggestions": []
        }
        
        # 分析错误日志
        error_patterns = self.analyze_error_patterns()
        analysis["error_patterns"] = error_patterns
        
        # 分析内存使用
        memory_analysis = self.analyze_memory_usage()
        analysis["memory_analysis"] = memory_analysis
        
        # 确定崩溃类型
        crash_type = self.determine_crash_type(error_patterns, memory_analysis)
        analysis["crash_type"] = crash_type
        
        # 生成建议
        suggestions = self.generate_suggestions(crash_type, error_patterns, memory_analysis)
        analysis["suggestions"] = suggestions
        
        return analysis
        
    def analyze_error_patterns(self) -> List[Dict]:
        """分析错误模式"""
        patterns = []
        
        # 查找特定错误类型
        error_keywords = {
            "memory_error": ["MemoryError", "memory", "out of memory", "malloc", "OOM"],
            "model_error": ["ModelError", "model", "Kronos", "tokenizer", "prediction"],
            "import_error": ["ImportError", "ModuleNotFoundError", "No module named"],
            "data_error": ["DataError", "data", "CSV", "JSON", "format"],
            "port_error": ["Address already in use", "port", "bind", "OSError"],
            "flask_error": ["Flask", "werkzeug", "route", "template", "static"]
        }
        
        for log_entry in self.error_log:
            content = log_entry["content"].lower()
            
            for error_type, keywords in error_keywords.items():
                if any(keyword.lower() in content for keyword in keywords):
                    patterns.append({
                        "type": error_type,
                        "timestamp": log_entry["timestamp"],
                        "content": log_entry["content"],
                        "log_type": log_entry["type"]
                    })
                    
        return patterns
        
    def analyze_memory_usage(self) -> Dict:
        """分析内存使用情况"""
        if not self.memory_log:
            return {"status": "no_data"}
            
        memory_values = [entry["rss"] for entry in self.memory_log]
        
        analysis = {
            "peak_memory": max(memory_values) if memory_values else 0,
            "avg_memory": sum(memory_values) / len(memory_values) if memory_values else 0,
            "final_memory": memory_values[-1] if memory_values else 0,
            "memory_growth": memory_values[-1] - memory_values[0] if len(memory_values) > 1 else 0,
            "status": "normal"
        }
        
        # 判断内存状态
        if analysis["peak_memory"] > 2000:  # 超过2GB
            analysis["status"] = "high_memory_usage"
        elif analysis["memory_growth"] > 1000:  # 增长超过1GB
            analysis["status"] = "memory_leak_suspected"
            
        return analysis
        
    def determine_crash_type(self, error_patterns: List[Dict], memory_analysis: Dict) -> str:
        """确定崩溃类型"""
        # 基于错误模式判断
        error_types = [pattern["type"] for pattern in error_patterns]
        error_type_counts = {error_type: error_types.count(error_type) for error_type in set(error_types)}
        
        # 基于内存分析判断
        if memory_analysis.get("status") == "high_memory_usage":
            return "memory_crash"
        elif memory_analysis.get("status") == "memory_leak_suspected":
            return "memory_leak_crash"
            
        # 基于错误频率判断
        if error_type_counts.get("memory_error", 0) > 0:
            return "memory_crash"
        elif error_type_counts.get("model_error", 0) > 0:
            return "model_crash"
        elif error_type_counts.get("port_error", 0) > 0:
            return "port_conflict_crash"
        elif error_type_counts.get("import_error", 0) > 0:
            return "dependency_crash"
        elif error_type_counts.get("flask_error", 0) > 0:
            return "server_crash"
            
        return "unknown_crash"
        
    def generate_suggestions(self, crash_type: str, error_patterns: List[Dict], memory_analysis: Dict) -> List[str]:
        """生成解决建议"""
        suggestions = []
        
        if crash_type == "memory_crash":
            suggestions.extend([
                "增加系统内存或关闭其他占用内存的程序",
                "减小批处理大小或模型参数",
                "使用更小的Kronos模型 (kronos-mini)",
                "检查内存泄漏问题"
            ])
        elif crash_type == "model_crash":
            suggestions.extend([
                "检查模型文件完整性",
                "重新下载模型文件",
                "验证模型配置文件",
                "检查模型版本兼容性"
            ])
        elif crash_type == "port_conflict_crash":
            suggestions.extend([
                "更改WebUI端口",
                "关闭占用端口的程序",
                "重启系统后重试"
            ])
        elif crash_type == "dependency_crash":
            suggestions.extend([
                "安装缺失的依赖包",
                "更新requirements.txt",
                "检查Python环境",
                "重新创建虚拟环境"
            ])
        elif crash_type == "server_crash":
            suggestions.extend([
                "检查Flask配置",
                "验证模板文件",
                "检查静态文件路径",
                "查看Flask日志"
            ])
        else:
            suggestions.extend([
                "查看详细错误日志",
                "检查系统资源",
                "验证配置文件",
                "联系技术支持"
            ])
            
        return suggestions
        
    def generate_error_report(self, tracking_data: Dict) -> str:
        """生成错误报告"""
        report = []
        report.append("=" * 60)
        report.append("Kronos WebUI 错误追踪报告")
        report.append("=" * 60)
        report.append(f"追踪时间: {tracking_data['timestamp']}")
        report.append(f"运行时长: {tracking_data['duration']:.1f}秒")
        report.append("")
        
        # 崩溃类型
        analysis = tracking_data["analysis"]
        report.append(f"🔍 崩溃类型: {analysis['crash_type']}")
        report.append("")
        
        # 错误模式
        if analysis["error_patterns"]:
            report.append("📋 发现的错误模式:")
            for pattern in analysis["error_patterns"][-5:]:  # 显示最近5个
                report.append(f"  [{pattern['timestamp']}] {pattern['type']}: {pattern['content'][:100]}")
        else:
            report.append("📋 未发现明显错误模式")
        report.append("")
        
        # 内存分析
        memory_analysis = analysis["memory_analysis"]
        if memory_analysis.get("status") != "no_data":
            report.append("💾 内存使用分析:")
            report.append(f"  峰值内存: {memory_analysis.get('peak_memory', 0)}MB")
            report.append(f"  平均内存: {memory_analysis.get('avg_memory', 0):.1f}MB")
            report.append(f"  内存增长: {memory_analysis.get('memory_growth', 0):.1f}MB")
            report.append(f"  状态: {memory_analysis.get('status', 'unknown')}")
        else:
            report.append("💾 无内存使用数据")
        report.append("")
        
        # 建议
        suggestions = analysis["suggestions"]
        if suggestions:
            report.append("💡 解决建议:")
            for i, suggestion in enumerate(suggestions, 1):
                report.append(f"  {i}. {suggestion}")
        else:
            report.append("💡 暂无具体建议")
            
        report.append("")
        report.append("=" * 60)
        
        return "\n".join(report)


def main():
    """主函数"""
    print("🚀 启动 WebUI 错误追踪器...")
    
    tracker = WebUIErrorTracker()
    tracker.start_tracking()
    
    print("✅ 错误追踪完成")


if __name__ == "__main__":
    main()