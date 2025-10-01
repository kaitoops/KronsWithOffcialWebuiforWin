#!/usr/bin/env python3
"""
Kronos WebUI 诊断和追踪系统
用于诊断WebUI崩溃问题，区分是模型问题还是服务器代码问题
"""

import os
import sys
import time
import json
import psutil
import logging
import traceback
import subprocess
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

class DiagnosticSystem:
    def __init__(self, log_dir: str = "diagnostic_logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.setup_logging()
        self.diagnostic_results = {}
        
    def setup_logging(self):
        """设置日志系统"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.log_dir / f"diagnostic_{timestamp}.log"
        
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"诊断系统启动，日志文件: {log_file}")
        
    def check_system_resources(self) -> Dict:
        """检查系统资源"""
        self.logger.info("检查系统资源...")
        
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        cpu_percent = psutil.cpu_percent(interval=1)
        
        resources = {
            "memory": {
                "total": memory.total // (1024**3),  # GB
                "available": memory.available // (1024**3),  # GB
                "percent": memory.percent,
                "status": "normal" if memory.percent < 80 else "warning"
            },
            "disk": {
                "total": disk.total // (1024**3),  # GB
                "free": disk.free // (1024**3),  # GB
                "percent": (disk.used / disk.total) * 100,
                "status": "normal" if (disk.used / disk.total) < 80 else "warning"
            },
            "cpu": {
                "percent": cpu_percent,
                "status": "normal" if cpu_percent < 80 else "warning"
            }
        }
        
        self.logger.info(f"系统资源检查结果: {json.dumps(resources, indent=2, ensure_ascii=False)}")
        return resources
        
    def check_model_files(self) -> Dict:
        """检查模型文件完整性"""
        self.logger.info("检查模型文件完整性...")
        
        model_dir = Path("local_models")
        models = {
            "Kronos-mini": {
                "path": model_dir / "Kronos-mini",
                "required_files": ["config.json", "model.safetensors"]
            },
            "Kronos-small": {
                "path": model_dir / "Kronos-small", 
                "required_files": ["config.json", "model.safetensors"]
            },
            "Kronos-base": {
                "path": model_dir / "Kronos-base",
                "required_files": ["config.json", "model.safetensors"]
            },
            "Kronos-Tokenizer-base": {
                "path": model_dir / "Kronos-Tokenizer-base",
                "required_files": ["config.json", "model.safetensors"]
            }
        }
        
        results = {}
        for model_name, model_info in models.items():
            model_path = model_info["path"]
            required_files = model_info["required_files"]
            
            if not model_path.exists():
                results[model_name] = {"status": "missing", "error": f"目录不存在: {model_path}"}
                continue
                
            missing_files = []
            file_sizes = {}
            
            for file_name in required_files:
                file_path = model_path / file_name
                if not file_path.exists():
                    missing_files.append(file_name)
                else:
                    file_size = file_path.stat().st_size
                    file_sizes[file_name] = file_size
                    
            if missing_files:
                results[model_name] = {
                    "status": "incomplete",
                    "missing_files": missing_files,
                    "error": f"缺少文件: {missing_files}"
                }
            else:
                results[model_name] = {
                    "status": "complete",
                    "files": file_sizes,
                    "total_size": sum(file_sizes.values()) // (1024*1024)  # MB
                }
                
        self.logger.info(f"模型文件检查结果: {json.dumps(results, indent=2, ensure_ascii=False)}")
        return results
        
    def check_data_files(self) -> Dict:
        """检查数据文件"""
        self.logger.info("检查数据文件...")
        
        data_dir = Path("data")
        results = {}
        
        # 检查主要数据文件
        main_data_files = [
            "588000.csv",
            "588000.json", 
            "588000_webui_format.json"
        ]
        
        for file_name in main_data_files:
            file_path = data_dir / file_name
            if file_path.exists():
                try:
                    file_size = file_path.stat().st_size
                    if file_name.endswith('.json'):
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            results[file_name] = {
                                "status": "valid",
                                "size": file_size,
                                "records": len(data) if isinstance(data, list) else "N/A"
                            }
                    else:
                        results[file_name] = {
                            "status": "exists",
                            "size": file_size
                        }
                except Exception as e:
                    results[file_name] = {
                        "status": "error",
                        "error": str(e)
                    }
            else:
                results[file_name] = {"status": "missing"}
                
        self.logger.info(f"数据文件检查结果: {json.dumps(results, indent=2, ensure_ascii=False)}")
        return results
        
    def test_model_loading(self) -> Dict:
        """测试模型加载"""
        self.logger.info("测试模型加载...")
        
        try:
            # 尝试导入模型相关模块
            sys.path.append('model')
            from model.kronos import Kronos, KronosTokenizer, KronosPredictor
            
            # 测试基本模型加载（不加载实际权重）
            start_time = time.time()
            
            # 测试tokenizer加载
            tokenizer_path = "local_models/Kronos-Tokenizer-base"
            if Path(tokenizer_path).exists():
                tokenizer = KronosTokenizer.from_pretrained(tokenizer_path)
                tokenizer_status = "success"
            else:
                tokenizer_status = "missing_tokenizer"
                
            load_time = time.time() - start_time
            
            result = {
                "status": "success",
                "tokenizer_status": tokenizer_status,
                "load_time": round(load_time, 2),
                "memory_usage": self.get_memory_usage()
            }
            
        except Exception as e:
            result = {
                "status": "error",
                "error": str(e),
                "traceback": traceback.format_exc()
            }
            
        self.logger.info(f"模型加载测试结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return result
        
    def test_webui_endpoints(self, port: int = 7070) -> Dict:
        """测试WebUI端点"""
        self.logger.info("测试WebUI端点...")
        
        base_url = f"http://127.0.0.1:{port}"
        results = {}
        
        # 测试各个端点
        endpoints = [
            ("/", "GET", "主页"),
            ("/api/available-models", "GET", "可用模型列表"),
            ("/api/model-status", "GET", "模型状态"),
            ("/api/data-files", "GET", "数据文件列表")
        ]
        
        for endpoint, method, description in endpoints:
            try:
                url = base_url + endpoint
                start_time = time.time()
                
                if method == "GET":
                    response = requests.get(url, timeout=10)
                else:
                    response = requests.post(url, timeout=10)
                    
                response_time = time.time() - start_time
                
                results[endpoint] = {
                    "status": "success" if response.status_code == 200 else "error",
                    "status_code": response.status_code,
                    "response_time": round(response_time, 2),
                    "description": description
                }
                
                if response.status_code != 200:
                    results[endpoint]["error_content"] = response.text[:200]
                    
            except requests.exceptions.ConnectionError:
                results[endpoint] = {
                    "status": "connection_error",
                    "error": "无法连接到服务器",
                    "description": description
                }
            except requests.exceptions.Timeout:
                results[endpoint] = {
                    "status": "timeout",
                    "error": "请求超时",
                    "description": description
                }
            except Exception as e:
                results[endpoint] = {
                    "status": "error",
                    "error": str(e),
                    "description": description
                }
                
        self.logger.info(f"WebUI端点测试结果: {json.dumps(results, indent=2, ensure_ascii=False)}")
        return results
        
    def get_memory_usage(self) -> Dict:
        """获取当前内存使用情况"""
        process = psutil.Process()
        memory_info = process.memory_info()
        
        return {
            "rss": memory_info.rss // (1024*1024),  # MB
            "vms": memory_info.vms // (1024*1024),  # MB
            "percent": process.memory_percent()
        }
        
    def run_webui_with_monitoring(self, port: int = 7070, timeout: int = 30) -> Dict:
        """运行WebUI并监控其状态"""
        self.logger.info(f"启动WebUI监控测试，端口: {port}, 超时: {timeout}秒")
        
        # 检查端口是否被占用
        if self.is_port_in_use(port):
            self.logger.warning(f"端口 {port} 已被占用，尝试终止占用进程")
            self.kill_process_on_port(port)
            time.sleep(2)
            
        # 启动WebUI服务器
        try:
            process = subprocess.Popen([
                sys.executable, "app.py"
            ], cwd="webui", stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            self.logger.info(f"WebUI进程已启动，PID: {process.pid}")
            
            # 等待服务器启动
            time.sleep(5)
            
            # 测试服务器是否响应
            server_status = self.test_server_responsive(port)
            
            if server_status["responsive"]:
                self.logger.info("WebUI服务器响应正常")
                # 进行更详细的测试
                endpoint_tests = self.test_webui_endpoints(port)
                
                # 测试模型加载
                model_test = self.test_model_loading_via_api(port)
                
                result = {
                    "status": "running",
                    "pid": process.pid,
                    "server_test": server_status,
                    "endpoint_tests": endpoint_tests,
                    "model_test": model_test,
                    "memory_usage": self.get_memory_usage()
                }
            else:
                self.logger.error("WebUI服务器无响应")
                # 获取错误输出
                stdout, stderr = process.communicate(timeout=5)
                result = {
                    "status": "not_responsive",
                    "pid": process.pid,
                    "server_test": server_status,
                    "stdout": stdout,
                    "stderr": stderr,
                    "memory_usage": self.get_memory_usage()
                }
                
            # 终止进程
            process.terminate()
            process.wait(timeout=5)
            
        except subprocess.TimeoutExpired:
            process.kill()
            result = {
                "status": "timeout",
                "error": "进程终止超时"
            }
        except Exception as e:
            result = {
                "status": "error",
                "error": str(e),
                "traceback": traceback.format_exc()
            }
            
        self.logger.info(f"WebUI监控测试结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return result
        
    def test_server_responsive(self, port: int = 7070, max_retries: int = 10) -> Dict:
        """测试服务器是否响应"""
        base_url = f"http://127.0.0.1:{port}"
        
        for retry in range(max_retries):
            try:
                response = requests.get(base_url + "/api/available-models", timeout=5)
                return {
                    "responsive": True,
                    "status_code": response.status_code,
                    "retry_count": retry,
                    "response_time": 0  # 可以添加响应时间计算
                }
            except requests.exceptions.ConnectionError:
                time.sleep(2)
                continue
            except Exception as e:
                time.sleep(2)
                continue
                
        return {
            "responsive": False,
            "retry_count": max_retries,
            "error": "服务器无响应"
        }
        
    def test_model_loading_via_api(self, port: int = 7070) -> Dict:
        """通过API测试模型加载"""
        self.logger.info("通过API测试模型加载...")
        
        try:
            base_url = f"http://127.0.0.1:{port}"
            
            # 首先检查模型状态
            status_response = requests.get(base_url + "/api/model-status", timeout=10)
            if status_response.status_code != 200:
                return {
                    "status": "api_error",
                    "error": f"模型状态API返回状态码: {status_response.status_code}"
                }
                
            # 尝试加载模型
            load_data = {
                "model_key": "kronos-mini",
                "device": "cpu",
                "use_local": True
            }
            
            start_time = time.time()
            load_response = requests.post(
                base_url + "/api/load-model",
                json=load_data,
                timeout=60  # 模型加载可能需要更长时间
            )
            load_time = time.time() - start_time
            
            return {
                "status": "success" if load_response.status_code == 200 else "error",
                "status_code": load_response.status_code,
                "load_time": round(load_time, 2),
                "response": load_response.json() if load_response.status_code == 200 else load_response.text[:200]
            }
            
        except requests.exceptions.Timeout:
            return {
                "status": "timeout",
                "error": "模型加载超时"
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
            
    def is_port_in_use(self, port: int) -> bool:
        """检查端口是否被占用"""
        for conn in psutil.net_connections():
            if conn.laddr.port == port:
                return True
        return False
        
    def kill_process_on_port(self, port: int):
        """终止占用端口的进程"""
        for conn in psutil.net_connections():
            if conn.laddr.port == port and conn.pid:
                try:
                    process = psutil.Process(conn.pid)
                    process.terminate()
                    self.logger.info(f"已终止进程 {conn.pid} (占用端口 {port})")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
                    
    def run_full_diagnostics(self) -> Dict:
        """运行完整的诊断测试"""
        self.logger.info("开始完整诊断测试...")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "system_resources": self.check_system_resources(),
            "model_files": self.check_model_files(),
            "data_files": self.check_data_files(),
            "standalone_model_test": self.test_model_loading(),
            "webui_test": self.run_webui_with_monitoring()
        }
        
        # 生成诊断报告
        report = self.generate_diagnostic_report(results)
        
        # 保存结果
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = self.log_dir / f"diagnostic_results_{timestamp}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
            
        self.logger.info(f"诊断完成，结果保存到: {result_file}")
        return results, report
        
    def generate_diagnostic_report(self, results: Dict) -> str:
        """生成诊断报告"""
        report = []
        report.append("=" * 60)
        report.append("Kronos WebUI 诊断报告")
        report.append("=" * 60)
        report.append(f"诊断时间: {results['timestamp']}")
        report.append("")
        
        # 系统资源
        resources = results["system_resources"]
        report.append("📊 系统资源状态:")
        report.append(f"  💾 内存: {resources['memory']['available']}GB 可用 / {resources['memory']['total']}GB 总计 ({resources['memory']['percent']}%)")
        report.append(f"  💽 磁盘: {resources['disk']['free']}GB 可用 / {resources['disk']['total']}GB 总计 ({resources['disk']['percent']:.1f}%)")
        report.append(f"  ⚡ CPU: {resources['cpu']['percent']}%")
        report.append("")
        
        # 模型文件
        model_files = results["model_files"]
        report.append("🤖 模型文件状态:")
        for model_name, status in model_files.items():
            if status["status"] == "complete":
                report.append(f"  ✅ {model_name}: 完整 ({status['total_size']}MB)")
            else:
                report.append(f"  ❌ {model_name}: {status.get('error', '未知错误')}")
        report.append("")
        
        # 数据文件
        data_files = results["data_files"]
        report.append("📁 数据文件状态:")
        for file_name, status in data_files.items():
            if status["status"] == "valid":
                report.append(f"  ✅ {file_name}: 有效 ({status['records']} 条记录)")
            elif status["status"] == "exists":
                report.append(f"  ℹ️ {file_name}: 存在 ({status['size']} bytes)")
            else:
                report.append(f"  ❌ {file_name}: {status.get('error', '问题')}")
        report.append("")
        
        # 独立模型测试
        model_test = results["standalone_model_test"]
        report.append("🔧 独立模型加载测试:")
        if model_test["status"] == "success":
            report.append(f"  ✅ 模型加载成功 (耗时: {model_test['load_time']}s)")
            report.append(f"  💾 内存使用: {model_test['memory_usage']['rss']}MB")
        else:
            report.append(f"  ❌ 模型加载失败: {model_test.get('error', '未知错误')}")
        report.append("")
        
        # WebUI测试
        webui_test = results["webui_test"]
        report.append("🌐 WebUI 测试:")
        report.append(f"  状态: {webui_test['status']}")
        
        if webui_test['status'] == 'running':
            # 端点测试结果
            endpoint_tests = webui_test.get('endpoint_tests', {})
            success_count = sum(1 for test in endpoint_tests.values() if test['status'] == 'success')
            total_count = len(endpoint_tests)
            report.append(f"  📍 API端点: {success_count}/{total_count} 通过")
            
            # 模型加载测试
            model_api_test = webui_test.get('model_test', {})
            if model_api_test.get('status') == 'success':
                report.append(f"  🎯 模型API加载: 成功 (耗时: {model_api_test['load_time']}s)")
            else:
                report.append(f"  🎯 模型API加载: 失败 - {model_api_test.get('error', '未知错误')}")
                
        elif webui_test['status'] == 'not_responsive':
            report.append(f"  📄 标准输出: {webui_test.get('stdout', '无')}")
            report.append(f"  ⚠️ 错误输出: {webui_test.get('stderr', '无')}")
            
        report.append("")
        
        # 问题诊断
        report.append("🔍 问题诊断:")
        problems = self.identify_problems(results)
        if problems:
            for problem in problems:
                report.append(f"  ⚠️ {problem}")
        else:
            report.append("  ✅ 未发现明显问题")
            
        report.append("")
        report.append("=" * 60)
        
        return "\n".join(report)
        
    def identify_problems(self, results: Dict) -> List[str]:
        """识别问题"""
        problems = []
        
        # 检查系统资源
        resources = results["system_resources"]
        if resources["memory"]["percent"] > 80:
            problems.append("内存使用率过高，可能影响模型加载")
        if resources["disk"]["percent"] > 80:
            problems.append("磁盘使用率过高")
            
        # 检查模型文件
        model_files = results["model_files"]
        incomplete_models = [name for name, status in model_files.items() if status["status"] != "complete"]
        if incomplete_models:
            problems.append(f"模型文件不完整: {', '.join(incomplete_models)}")
            
        # 检查独立模型测试
        model_test = results["standalone_model_test"]
        if model_test["status"] != "success":
            problems.append(f"独立模型加载失败: {model_test.get('error', '未知错误')}")
            
        # 检查WebUI测试
        webui_test = results["webui_test"]
        if webui_test["status"] == "not_responsive":
            stderr = webui_test.get("stderr", "")
            if "MemoryError" in stderr or "memory" in stderr.lower():
                problems.append("WebUI因内存错误崩溃")
            elif "ModelError" in stderr or "model" in stderr.lower():
                problems.append("WebUI因模型错误崩溃")
            elif "ImportError" in stderr or "ModuleNotFoundError" in stderr:
                problems.append("WebUI因依赖缺失崩溃")
            else:
                problems.append("WebUI无响应，需要查看详细日志")
        elif webui_test["status"] == "timeout":
            problems.append("WebUI启动超时")
            
        return problems


def main():
    """主函数"""
    print("🚀 启动 Kronos WebUI 诊断系统...")
    
    diagnostic = DiagnosticSystem()
    results, report = diagnostic.run_full_diagnostics()
    
    print("\n" + report)
    
    # 保存报告
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = diagnostic.log_dir / f"diagnostic_report_{timestamp}.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
        
    print(f"📄 诊断报告已保存到: {report_file}")
    
    return results, report


if __name__ == "__main__":
    main()