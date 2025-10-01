"""
Kronos Model Loading Tracker
模型加载问题追踪系统
"""

import json
import os
import time
import traceback
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import threading
import queue

@dataclass
class ModelLoadingEvent:
    """模型加载事件数据结构"""
    timestamp: str
    event_type: str  # 'start', 'success', 'error', 'warning', 'info'
    model_key: str
    model_id: str
    tokenizer_id: str
    device: str
    use_local: bool
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    error_traceback: Optional[str] = None
    duration_ms: Optional[float] = None
    memory_usage_mb: Optional[float] = None
    load_source: Optional[str] = None  # 'local', 'online', 'cache'
    context_length: Optional[int] = None
    params_count: Optional[str] = None
    additional_info: Optional[Dict[str, Any]] = None

class ModelLoadingTracker:
    """模型加载追踪器"""
    
    def __init__(self, log_dir: str = "model_loading_logs"):
        self.log_dir = log_dir
        self.events_queue = queue.Queue()
        self.is_running = False
        self.worker_thread = None
        self.current_session_id = None
        self.session_start_time = None
        
        # 创建日志目录
        os.makedirs(log_dir, exist_ok=True)
        
        # 启动后台工作线程
        self.start()
    
    def start(self):
        """启动追踪器"""
        if not self.is_running:
            self.is_running = True
            self.current_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.session_start_time = time.time()
            self.worker_thread = threading.Thread(target=self._worker, daemon=True)
            self.worker_thread.start()
            self.log_event("system", "tracker_started", "Model loading tracker started")
    
    def stop(self):
        """停止追踪器"""
        if self.is_running:
            self.is_running = False
            self.events_queue.put(None)  # 发送停止信号
            if self.worker_thread:
                self.worker_thread.join(timeout=5)
            self.log_event("system", "tracker_stopped", "Model loading tracker stopped")
    
    def log_event(self, event_type: str, model_key: str = "", message: str = "", 
                  model_id: str = "", tokenizer_id: str = "", device: str = "cpu",
                  use_local: bool = True, error: Optional[Exception] = None,
                  duration_ms: Optional[float] = None, **kwargs):
        """记录模型加载事件"""
        
        event = ModelLoadingEvent(
            timestamp=datetime.now().isoformat(),
            event_type=event_type,
            model_key=model_key,
            model_id=model_id,
            tokenizer_id=tokenizer_id,
            device=device,
            use_local=use_local,
            error_type=type(error).__name__ if error else None,
            error_message=str(error) if error else None,
            error_traceback=traceback.format_exc() if error else None,
            duration_ms=duration_ms,
            additional_info=kwargs if kwargs else None
        )
        
        self.events_queue.put(event)
    
    def _worker(self):
        """后台工作线程"""
        while self.is_running:
            try:
                event = self.events_queue.get(timeout=1)
                if event is None:  # 停止信号
                    break
                
                self._process_event(event)
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ ModelLoadingTracker worker error: {e}")
    
    def _process_event(self, event: ModelLoadingEvent):
        """处理事件"""
        try:
            # 保存到会话日志文件
            session_file = os.path.join(self.log_dir, f"session_{self.current_session_id}.jsonl")
            with open(session_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(event), ensure_ascii=False) + '\n')
            
            # 如果是错误事件，额外保存详细错误报告
            if event.event_type == 'error':
                self._save_error_report(event)
            
            # 如果是警告事件，保存警告报告
            elif event.event_type == 'warning':
                self._save_warning_report(event)
            
            # 更新统计信息
            self._update_statistics(event)
            
            # 控制台输出
            self._print_event(event)
            
        except Exception as e:
            print(f"❌ Failed to process event: {e}")
    
    def _save_error_report(self, event: ModelLoadingEvent):
        """保存详细错误报告"""
        error_report = {
            "session_id": self.current_session_id,
            "error_timestamp": event.timestamp,
            "model_key": event.model_key,
            "model_id": event.model_id,
            "tokenizer_id": event.tokenizer_id,
            "device": event.device,
            "use_local": event.use_local,
            "error_type": event.error_type,
            "error_message": event.error_message,
            "error_traceback": event.error_traceback,
            "system_info": self._get_system_info(),
            "troubleshooting_suggestions": self._get_troubleshooting_suggestions(event)
        }
        
        error_file = os.path.join(self.log_dir, f"error_report_{self.current_session_id}_{event.model_key}.json")
        with open(error_file, 'w', encoding='utf-8') as f:
            json.dump(error_report, f, ensure_ascii=False, indent=2)
    
    def _save_warning_report(self, event: ModelLoadingEvent):
        """保存警告报告（用于追踪潜在问题）"""
        warning_report = {
            "session_id": self.current_session_id,
            "warning_timestamp": event.timestamp,
            "model_key": event.model_key,
            "model_id": event.model_id,
            "tokenizer_id": event.tokenizer_id,
            "device": event.device,
            "use_local": event.use_local,
            "warning_message": event.error_message,
            "system_info": self._get_system_info(),
            "potential_issues": self._get_warning_analysis(event)
        }
        
        warning_file = os.path.join(self.log_dir, f"warning_report_{self.current_session_id}_{event.model_key}.json")
        with open(warning_file, 'w', encoding='utf-8') as f:
            json.dump(warning_report, f, ensure_ascii=False, indent=2)
    
    def _get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        try:
            import psutil
            import platform
            
            return {
                "platform": platform.platform(),
                "python_version": platform.python_version(),
                "cpu_count": psutil.cpu_count(),
                "memory_total_gb": psutil.virtual_memory().total / (1024**3),
                "memory_available_gb": psutil.virtual_memory().available / (1024**3),
                "disk_usage": {
                    "total_gb": psutil.disk_usage('/').total / (1024**3),
                    "free_gb": psutil.disk_usage('/').free / (1024**3),
                    "percent": psutil.disk_usage('/').percent
                }
            }
        except ImportError:
            return {"error": "psutil not available"}
    
    def _get_troubleshooting_suggestions(self, event: ModelLoadingEvent) -> List[str]:
        """获取故障排除建议"""
        suggestions = []
        
        if event.error_type == "ImportError":
            suggestions.extend([
                "检查Kronos模型库是否正确安装",
                "确认所有依赖项已安装: pip install -r requirements.txt",
                "检查Python路径是否包含模型库目录"
            ])
        
        elif event.error_type == "FileNotFoundError":
            suggestions.extend([
                "检查本地模型文件是否存在",
                "确认模型配置文件路径正确",
                "尝试重新下载模型文件"
            ])
        
        elif event.error_type == "RuntimeError":
            if "CUDA" in str(event.error_message):
                suggestions.extend([
                    "检查CUDA驱动是否正确安装",
                    "确认GPU内存是否充足",
                    "尝试使用CPU模式加载模型"
                ])
            else:
                suggestions.extend([
                    "检查系统内存是否充足",
                    "尝试重启Python进程",
                    "检查模型文件是否损坏"
                ])
        
        elif event.error_type == "ValueError":
            suggestions.extend([
                "检查模型配置参数是否正确",
                "确认模型版本兼容性",
                "检查输入数据格式"
            ])
        
        # 通用建议
        suggestions.extend([
            "检查网络连接（在线模型）",
            "查看详细错误日志获取更多信息",
            "尝试使用不同的模型版本",
            "联系技术支持获取帮助"
        ])
        
        return suggestions
    
    def _get_warning_analysis(self, event: ModelLoadingEvent) -> List[str]:
        """分析警告事件，提供潜在问题分析"""
        analysis = []
        
        warning_msg = str(event.error_message).lower()
        
        if "local model not found" in warning_msg:
            analysis.extend([
                "本地模型文件可能不存在或路径不正确",
                "检查models目录结构是否正确",
                "确认模型配置文件中的路径设置"
            ])
        
        elif "failed to load local model" in warning_msg:
            analysis.extend([
                "本地模型文件可能损坏",
                "检查模型文件完整性",
                "尝试重新下载模型文件"
            ])
        
        elif "falling back to online" in warning_msg:
            analysis.extend([
                "系统正在回退到在线模型",
                "检查网络连接是否稳定",
                "考虑优化本地模型配置"
            ])
        
        elif "trying online" in warning_msg:
            analysis.extend([
                "正在尝试在线模型加载",
                "检查网络连接",
                "确认模型仓库可访问性"
            ])
        
        # 通用分析
        analysis.extend([
            "警告可能表示潜在的性能问题",
            "建议监控系统资源使用情况",
            "定期检查模型加载日志"
        ])
        
        return analysis
    
    def _update_statistics(self, event: ModelLoadingEvent):
        """更新统计信息"""
        stats_file = os.path.join(self.log_dir, "loading_statistics.json")
        
        try:
            if os.path.exists(stats_file):
                with open(stats_file, 'r', encoding='utf-8') as f:
                    stats = json.load(f)
            else:
                stats = {
                    "total_attempts": 0,
                    "successful_loads": 0,
                    "failed_loads": 0,
                    "error_types": {},
                    "model_stats": {},
                    "device_stats": {},
                    "average_load_time_ms": 0
                }
            
            # 更新统计
            stats["total_attempts"] += 1
            
            if event.event_type == "success":
                stats["successful_loads"] += 1
                if event.duration_ms:
                    # 更新平均加载时间
                    total_time = stats["average_load_time_ms"] * (stats["successful_loads"] - 1)
                    stats["average_load_time_ms"] = (total_time + event.duration_ms) / stats["successful_loads"]
            
            elif event.event_type == "error":
                stats["failed_loads"] += 1
                # 统计错误类型
                if event.error_type:
                    stats["error_types"][event.error_type] = stats["error_types"].get(event.error_type, 0) + 1
            
            # 按模型统计
            if event.model_key:
                if event.model_key not in stats["model_stats"]:
                    stats["model_stats"][event.model_key] = {"attempts": 0, "successes": 0, "failures": 0}
                
                stats["model_stats"][event.model_key]["attempts"] += 1
                if event.event_type == "success":
                    stats["model_stats"][event.model_key]["successes"] += 1
                elif event.event_type == "error":
                    stats["model_stats"][event.model_key]["failures"] += 1
            
            # 按设备统计
            if event.device:
                if event.device not in stats["device_stats"]:
                    stats["device_stats"][event.device] = {"attempts": 0, "successes": 0, "failures": 0}
                
                stats["device_stats"][event.device]["attempts"] += 1
                if event.event_type == "success":
                    stats["device_stats"][event.device]["successes"] += 1
                elif event.event_type == "error":
                    stats["device_stats"][event.device]["failures"] += 1
            
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"❌ Failed to update statistics: {e}")
    
    def _print_event(self, event: ModelLoadingEvent):
        """打印事件到控制台"""
        timestamp = event.timestamp[:19].replace('T', ' ')
        
        if event.event_type == "error":
            print(f"❌ [{timestamp}] Model loading error: {event.model_key}")
            print(f"   Error type: {event.error_type}")
            print(f"   Error message: {event.error_message}")
        
        elif event.event_type == "success":
            print(f"✅ [{timestamp}] Model loaded successfully: {event.model_key}")
            if event.duration_ms:
                print(f"   Load time: {event.duration_ms:.2f}ms")
            if event.load_source:
                print(f"   Source: {event.load_source}")
        
        elif event.event_type == "warning":
            print(f"⚠️  [{timestamp}] Model loading warning: {event.model_key}")
            print(f"   Message: {event.error_message}")
        
        elif event.event_type == "info":
            print(f"ℹ️  [{timestamp}] Model loading info: {event.model_key}")
            print(f"   Message: {event.error_message}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        stats_file = os.path.join(self.log_dir, "loading_statistics.json")
        
        try:
            if os.path.exists(stats_file):
                with open(stats_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return {"message": "No statistics available yet"}
        except Exception as e:
            return {"error": f"Failed to load statistics: {e}"}
    
    def get_recent_errors(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近的错误记录"""
        errors = []
        
        try:
            # 查找最近的错误报告文件
            error_files = [f for f in os.listdir(self.log_dir) if f.startswith("error_report_") and f.endswith(".json")]
            error_files.sort(reverse=True)
            
            for error_file in error_files[:limit]:
                file_path = os.path.join(self.log_dir, error_file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    error_data = json.load(f)
                    errors.append({
                        "timestamp": error_data["error_timestamp"],
                        "model_key": error_data["model_key"],
                        "error_type": error_data["error_type"],
                        "error_message": error_data["error_message"]
                    })
            
            return errors
            
        except Exception as e:
            return [{"error": f"Failed to get recent errors: {e}"}]

# 全局追踪器实例
_model_loading_tracker = None

def get_model_loading_tracker() -> ModelLoadingTracker:
    """获取全局模型加载追踪器实例"""
    global _model_loading_tracker
    if _model_loading_tracker is None:
        _model_loading_tracker = ModelLoadingTracker()
    return _model_loading_tracker

def track_model_loading(event_type: str, model_key: str = "", **kwargs):
    """便捷函数记录模型加载事件"""
    tracker = get_model_loading_tracker()
    tracker.log_event(event_type, model_key, **kwargs)

if __name__ == "__main__":
    # 测试追踪器
    tracker = ModelLoadingTracker()
    
    # 模拟一些事件
    tracker.log_event("info", "kronos-mini", "Starting model loading test")
    
    try:
        # 模拟成功的模型加载
        tracker.log_event("start", "kronos-mini", "Loading model")
        time.sleep(0.1)
        tracker.log_event("success", "kronos-mini", "Model loaded successfully", 
                         duration_ms=150.5, load_source="local")
        
        # 模拟失败的模型加载
        tracker.log_event("start", "kronos-base", "Loading model")
        time.sleep(0.05)
        raise RuntimeError("CUDA out of memory")
        
    except RuntimeError as e:
        tracker.log_event("error", "kronos-base", "Model loading failed", error=e, 
                         duration_ms=75.2)
    
    # 显示统计信息
    print("\n📊 Statistics:")
    print(json.dumps(tracker.get_statistics(), indent=2, ensure_ascii=False))
    
    # 显示最近错误
    print("\n❌ Recent Errors:")
    print(json.dumps(tracker.get_recent_errors(), indent=2, ensure_ascii=False))
    
    tracker.stop()