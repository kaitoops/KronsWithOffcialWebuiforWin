#!/usr/bin/env python3
"""
整合版WebUI错误追踪器
专门用于捕获和分析整合版WebUI的各种错误
"""

import os
import sys
import time
import json
import traceback
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class WebUIErrorEvent:
    """WebUI错误事件数据结构"""
    timestamp: str
    event_type: str  # 'model_error', 'data_error', 'api_error', 'ui_error', 'system_error'
    error_level: str  # 'critical', 'error', 'warning', 'info'
    component: str  # 'model_loading', 'prediction', 'akshare', 'r_integration', 'web_server'
    error_type: str
    error_message: str
    error_traceback: Optional[str] = None
    request_data: Optional[Dict[str, Any]] = None
    response_data: Optional[Dict[str, Any]] = None
    user_info: Optional[Dict[str, Any]] = None
    system_info: Optional[Dict[str, Any]] = None
    suggestions: Optional[List[str]] = None


class IntegratedErrorTracker:
    """整合版WebUI错误追踪器"""
    
    def __init__(self, log_dir: str = "integrated_error_logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.current_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.error_events: List[WebUIErrorEvent] = []
        
        # 配置日志
        self._setup_logging()
        
        print(f"🔍 整合版WebUI错误追踪器已初始化 - 会话ID: {self.current_session_id}")
    
    def _setup_logging(self):
        """配置日志系统"""
        log_file = self.log_dir / f"webui_error_{self.current_session_id}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger('IntegratedWebUIErrorTracker')
    
    def track_error(self, 
                   event_type: str,
                   error_level: str,
                   component: str,
                   error_type: str,
                   error_message: str,
                   error_traceback: Optional[str] = None,
                   request_data: Optional[Dict[str, Any]] = None,
                   response_data: Optional[Dict[str, Any]] = None,
                   user_info: Optional[Dict[str, Any]] = None) -> None:
        """追踪错误事件"""
        
        event = WebUIErrorEvent(
            timestamp=datetime.now().isoformat(),
            event_type=event_type,
            error_level=error_level,
            component=component,
            error_type=error_type,
            error_message=error_message,
            error_traceback=error_traceback,
            request_data=request_data,
            response_data=response_data,
            user_info=user_info,
            system_info=self._get_system_info(),
            suggestions=self._generate_suggestions(event_type, error_type, component)
        )
        
        # 保存事件
        self.error_events.append(event)
        self._save_event(event)
        
        # 日志记录
        log_message = f"[{error_level.upper()}] {component} - {error_type}: {error_message}"
        if error_level == 'critical':
            self.logger.critical(log_message)
        elif error_level == 'error':
            self.logger.error(log_message)
        elif error_level == 'warning':
            self.logger.warning(log_message)
        else:
            self.logger.info(log_message)
    
    def track_model_error(self, 
                         model_key: str,
                         error_type: str,
                         error_message: str,
                         error_traceback: Optional[str] = None,
                         request_data: Optional[Dict[str, Any]] = None) -> None:
        """追踪模型相关错误"""
        
        user_info = {
            'model_key': model_key,
            'model_available': self._check_model_availability()
        }
        
        self.track_error(
            event_type='model_error',
            error_level='error',
            component='model_loading',
            error_type=error_type,
            error_message=error_message,
            error_traceback=error_traceback,
            request_data=request_data,
            user_info=user_info
        )
    
    def track_prediction_error(self,
                              model_key: str,
                              error_type: str,
                              error_message: str,
                              error_traceback: Optional[str] = None,
                              input_data: Optional[Dict[str, Any]] = None,
                              prediction_params: Optional[Dict[str, Any]] = None) -> None:
        """追踪预测相关错误"""
        
        request_data = {
            'model_key': model_key,
            'input_data': input_data,
            'prediction_params': prediction_params
        }
        
        self.track_error(
            event_type='prediction_error',
            error_level='error',
            component='prediction',
            error_type=error_type,
            error_message=error_message,
            error_traceback=error_traceback,
            request_data=request_data
        )
    
    def track_akshare_error(self,
                           function_name: str,
                           error_type: str,
                           error_message: str,
                           error_traceback: Optional[str] = None,
                           symbol: Optional[str] = None,
                           timeframe: Optional[str] = None) -> None:
        """追踪AKShare相关错误"""
        
        request_data = {
            'function_name': function_name,
            'symbol': symbol,
            'timeframe': timeframe
        }
        
        self.track_error(
            event_type='data_error',
            error_level='warning',
            component='akshare',
            error_type=error_type,
            error_message=error_message,
            error_traceback=error_traceback,
            request_data=request_data
        )
    
    def track_r_error(self,
                     script_name: str,
                     error_type: str,
                     error_message: str,
                     error_traceback: Optional[str] = None,
                     r_script: Optional[str] = None) -> None:
        """追踪R集成相关错误"""
        
        request_data = {
            'script_name': script_name,
            'r_script': r_script
        }
        
        self.track_error(
            event_type='integration_error',
            error_level='warning',
            component='r_integration',
            error_type=error_type,
            error_message=error_message,
            error_traceback=error_traceback,
            request_data=request_data
        )
    
    def track_api_error(self,
                       endpoint: str,
                       error_type: str,
                       error_message: str,
                       error_traceback: Optional[str] = None,
                       request_method: Optional[str] = None,
                       request_params: Optional[Dict[str, Any]] = None) -> None:
        """追踪API相关错误"""
        
        request_data = {
            'endpoint': endpoint,
            'method': request_method,
            'params': request_params
        }
        
        self.track_error(
            event_type='api_error',
            error_level='error',
            component='web_server',
            error_type=error_type,
            error_message=error_message,
            error_traceback=error_traceback,
            request_data=request_data
        )
    
    def _save_event(self, event: WebUIErrorEvent) -> None:
        """保存事件到文件"""
        try:
            # 保存到会话日志文件
            session_file = self.log_dir / f"session_{self.current_session_id}.jsonl"
            with open(session_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(event), ensure_ascii=False) + '\n')
            
            # 如果是严重错误，额外保存详细报告
            if event.error_level in ['critical', 'error']:
                self._save_error_report(event)
                
        except Exception as e:
            print(f"❌ 保存错误事件失败: {e}")
    
    def _save_error_report(self, event: WebUIErrorEvent) -> None:
        """保存详细错误报告"""
        try:
            error_report = {
                'session_id': self.current_session_id,
                'error_timestamp': event.timestamp,
                'event_type': event.event_type,
                'error_level': event.error_level,
                'component': event.component,
                'error_type': event.error_type,
                'error_message': event.error_message,
                'error_traceback': event.error_traceback,
                'request_data': event.request_data,
                'system_info': event.system_info,
                'suggestions': event.suggestions,
                'troubleshooting_guide': self._generate_troubleshooting_guide(event)
            }
            
            error_file = self.log_dir / f"error_report_{self.current_session_id}_{event.component}.json"
            with open(error_file, 'w', encoding='utf-8') as f:
                json.dump(error_report, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"❌ 保存错误报告失败: {e}")
    
    def _get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        try:
            import platform
            import psutil
            
            return {
                'platform': platform.platform(),
                'python_version': platform.python_version(),
                'cpu_usage': psutil.cpu_percent(),
                'memory_usage': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent if os.name == 'posix' else psutil.disk_usage('C:').percent,
                'process_memory': psutil.Process().memory_info().rss / 1024 / 1024  # MB
            }
        except Exception:
            return {'error': '无法获取系统信息'}
    
    def _check_model_availability(self) -> Dict[str, Any]:
        """检查模型可用性"""
        try:
            # 尝试导入模型模块
            from model.kronos import Kronos
            from model.module import KronosPredictor, KronosTokenizer
            
            return {
                'model_available': True,
                'kronos_imported': True,
                'predictor_imported': True,
                'tokenizer_imported': True
            }
        except ImportError as e:
            return {
                'model_available': False,
                'import_error': str(e)
            }
    
    def _generate_suggestions(self, event_type: str, error_type: str, component: str) -> List[str]:
        """生成解决建议"""
        suggestions = []
        
        # 模型相关错误建议
        if component == 'model_loading':
            suggestions.extend([
                "检查模型文件是否完整",
                "验证模型配置文件",
                "重新下载模型文件",
                "检查Python依赖包版本"
            ])
        
        # 预测相关错误建议
        elif component == 'prediction':
            suggestions.extend([
                "检查输入数据格式",
                "验证模型是否已加载",
                "检查预测参数设置",
                "尝试使用不同的模型"
            ])
        
        # AKShare相关错误建议
        elif component == 'akshare':
            suggestions.extend([
                "检查网络连接",
                "验证股票代码格式",
                "尝试不同的时间范围",
                "检查AKShare版本兼容性"
            ])
        
        # R集成相关错误建议
        elif component == 'r_integration':
            suggestions.extend([
                "检查R安装路径",
                "验证R脚本语法",
                "检查R包依赖",
                "查看R错误日志"
            ])
        
        # API相关错误建议
        elif component == 'web_server':
            suggestions.extend([
                "检查API端点路径",
                "验证请求参数格式",
                "查看Flask服务器日志",
                "重启WebUI服务"
            ])
        
        # 通用建议
        suggestions.extend([
            "查看详细错误日志",
            "检查系统资源使用情况",
            "重启应用程序",
            "联系技术支持"
        ])
        
        return suggestions
    
    def _generate_troubleshooting_guide(self, event: WebUIErrorEvent) -> Dict[str, Any]:
        """生成故障排除指南"""
        guide = {
            'immediate_actions': [
                "检查错误日志文件",
                "验证系统资源使用情况",
                "重启相关服务"
            ],
            'diagnostic_steps': [
                "运行诊断工具检查系统状态",
                "验证配置文件完整性",
                "测试基本功能"
            ],
            'recovery_procedures': [
                "备份当前数据",
                "尝试恢复默认配置",
                "重新安装依赖包"
            ]
        }
        
        return guide
    
    def get_recent_errors(self, hours: int = 24, limit: int = 50) -> List[Dict[str, Any]]:
        """获取最近N小时的错误"""
        errors = []
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        
        try:
            # 扫描所有会话文件
            for filename in os.listdir(self.log_dir):
                if filename.startswith('session_') and filename.endswith('.jsonl'):
                    filepath = os.path.join(self.log_dir, filename)
                    
                    with open(filepath, 'r', encoding='utf-8') as f:
                        for line in f:
                            try:
                                event_data = json.loads(line.strip())
                                event_time = datetime.fromisoformat(event_data['timestamp']).timestamp()
                                
                                if event_time >= cutoff_time and len(errors) < limit:
                                    errors.append(event_data)
                                    
                            except Exception:
                                continue
        except Exception as e:
            self.logger.error(f"获取错误列表失败: {e}")
        
        # 按时间排序
        errors.sort(key=lambda x: x['timestamp'], reverse=True)
        return errors
    
    def get_error_statistics(self, hours: int = 24) -> Dict[str, Any]:
        """获取错误统计信息"""
        errors = self.get_recent_errors(hours)
        
        if not errors:
            return {'total_errors': 0}
        
        # 按错误级别统计
        error_levels = {}
        error_types = {}
        components = {}
        
        for error in errors:
            level = error['error_level']
            error_type = error['error_type']
            component = error['component']
            
            error_levels[level] = error_levels.get(level, 0) + 1
            error_types[error_type] = error_types.get(error_type, 0) + 1
            components[component] = components.get(component, 0) + 1
        
        return {
            'total_errors': len(errors),
            'error_levels': error_levels,
            'error_types': error_types,
            'components': components,
            'time_period_hours': hours
        }
    
    def generate_error_report(self) -> str:
        """生成错误报告"""
        report = []
        report.append("=" * 70)
        report.append("整合版WebUI错误追踪报告")
        report.append("=" * 70)
        report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"会话ID: {self.current_session_id}")
        report.append("")
        
        # 错误统计
        stats = self.get_error_statistics(24)
        report.append("📊 24小时错误统计:")
        report.append(f"   总错误数: {stats.get('total_errors', 0)}")
        
        if stats.get('error_levels'):
            report.append("   错误级别分布:")
            for level, count in stats['error_levels'].items():
                report.append(f"     {level}: {count}")
        
        if stats.get('components'):
            report.append("   组件错误分布:")
            for component, count in stats['components'].items():
                report.append(f"     {component}: {count}")
        
        report.append("")
        
        # 最近错误
        recent_errors = self.get_recent_errors(24, 10)
        if recent_errors:
            report.append("🔍 最近10个错误:")
            for i, error in enumerate(recent_errors[:10], 1):
                timestamp = datetime.fromisoformat(error['timestamp']).strftime('%H:%M:%S')
                report.append(f"   {i}. [{timestamp}] {error['component']} - {error['error_type']}: {error['error_message'][:100]}")
        else:
            report.append("✅ 过去24小时内未发现错误")
        
        report.append("")
        report.append("💡 建议操作:")
        report.append("   1. 定期检查错误日志")
        report.append("   2. 监控系统资源使用")
        report.append("   3. 及时更新依赖包")
        report.append("   4. 备份重要数据")
        report.append("=" * 70)
        
        return '\n'.join(report)


# 全局错误追踪器实例
error_tracker = IntegratedErrorTracker()


def get_error_tracker() -> IntegratedErrorTracker:
    """获取全局错误追踪器实例"""
    return error_tracker


if __name__ == "__main__":
    # 测试错误追踪器
    tracker = IntegratedErrorTracker()
    
    # 模拟一些错误
    try:
        raise ImportError("测试模型导入错误")
    except Exception as e:
        tracker.track_model_error(
            model_key='kronos-mini',
            error_type='ImportError',
            error_message=str(e),
            error_traceback=traceback.format_exc()
        )
    
    # 生成报告
    print(tracker.generate_error_report())