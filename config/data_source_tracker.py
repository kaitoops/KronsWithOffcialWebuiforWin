"""
数据源错误追踪系统
追踪AKshare等数据源的下载错误和可用性
"""

import json
import os
import time
import traceback
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import pandas as pd
import akshare as ak

@dataclass
class DataSourceEvent:
    """数据源事件数据结构"""
    timestamp: str
    event_type: str  # 'download_start', 'download_success', 'download_error', 'test_start', 'test_success', 'test_error'
    data_source: str  # 'akshare', 'tushare', 'baostock', etc.
    symbol: str
    timeframe: str  # '1min', '5min', 'daily', etc.
    start_date: str
    end_date: str
    success: bool
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    error_traceback: Optional[str] = None
    data_count: Optional[int] = None
    download_duration_ms: Optional[float] = None
    file_path: Optional[str] = None
    additional_info: Optional[Dict[str, Any]] = None

class DataSourceTracker:
    """数据源追踪器"""
    
    def __init__(self, log_dir: str = "data_source_logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        
        # 当前会话文件
        self.session_file = os.path.join(
            self.log_dir, 
            f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        )
        
        # 错误统计文件
        self.error_stats_file = os.path.join(self.log_dir, "error_statistics.json")
        
        # 数据源可用性文件
        self.availability_file = os.path.join(self.log_dir, "data_source_availability.json")
        
        print(f"📊 数据源追踪器已启动")
        print(f"📁 日志目录: {self.log_dir}")
        print(f"📄 会话文件: {self.session_file}")
    
    def log_event(self, event: DataSourceEvent) -> None:
        """记录事件到日志文件"""
        try:
            with open(self.session_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(event), ensure_ascii=False) + '\n')
        except Exception as e:
            print(f"❌ 记录事件失败: {e}")
    
    def start_download(self, data_source: str, symbol: str, timeframe: str, 
                      start_date: str, end_date: str) -> DataSourceEvent:
        """开始下载事件"""
        event = DataSourceEvent(
            timestamp=datetime.now().isoformat(),
            event_type='download_start',
            data_source=data_source,
            symbol=symbol,
            timeframe=timeframe,
            start_date=start_date,
            end_date=end_date,
            success=False
        )
        self.log_event(event)
        return event
    
    def download_success(self, event: DataSourceEvent, data_count: int, 
                        file_path: str, duration_ms: float) -> None:
        """下载成功事件"""
        event.event_type = 'download_success'
        event.success = True
        event.data_count = data_count
        event.file_path = file_path
        event.download_duration_ms = duration_ms
        event.timestamp = datetime.now().isoformat()
        self.log_event(event)
    
    def download_error(self, event: DataSourceEvent, error: Exception) -> None:
        """下载错误事件"""
        event.event_type = 'download_error'
        event.success = False
        event.error_type = type(error).__name__
        event.error_message = str(error)
        event.error_traceback = traceback.format_exc()
        event.timestamp = datetime.now().isoformat()
        self.log_event(event)
    
    def test_data_source(self, data_source: str, symbol: str, timeframe: str,
                        start_date: str, end_date: str) -> Dict[str, Any]:
        """测试数据源可用性"""
        start_time = time.time()
        
        test_event = DataSourceEvent(
            timestamp=datetime.now().isoformat(),
            event_type='test_start',
            data_source=data_source,
            symbol=symbol,
            timeframe=timeframe,
            start_date=start_date,
            end_date=end_date,
            success=False
        )
        
        result = {
            'success': False,
            'data_count': 0,
            'error': None,
            'duration_ms': 0,
            'available_timeframes': []
        }
        
        try:
            # 根据数据源类型调用不同的测试方法
            if data_source == 'akshare':
                df = self._test_akshare(symbol, timeframe, start_date, end_date)
            else:
                raise ValueError(f"不支持的数据源: {data_source}")
            
            if df is not None and not df.empty:
                result['success'] = True
                result['data_count'] = len(df)
                result['available_timeframes'] = self._detect_available_timeframes(df)
                
                test_event.event_type = 'test_success'
                test_event.success = True
                test_event.data_count = len(df)
            else:
                result['error'] = '数据为空'
                test_event.error_message = '数据为空'
        
        except Exception as e:
            result['error'] = str(e)
            test_event.error_type = type(e).__name__
            test_event.error_message = str(e)
            test_event.error_traceback = traceback.format_exc()
        
        finally:
            result['duration_ms'] = (time.time() - start_time) * 1000
            test_event.download_duration_ms = result['duration_ms']
            test_event.timestamp = datetime.now().isoformat()
            self.log_event(test_event)
        
        return result
    
    def _test_akshare(self, symbol: str, timeframe: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """测试AKshare数据源"""
        try:
            # 尝试不同的股票代码格式
            stock_formats = [
                symbol,  # 原始格式
                symbol.replace('.SH', '').replace('.SZ', ''),  # 纯数字
                symbol.lower().replace('.sh', '').replace('.sz', ''),  # 小写
                symbol.upper().replace('.SH', '').replace('.SZ', '')  # 大写
            ]
            
            df = None
            
            for stock_code in stock_formats:
                try:
                    if timeframe == '1min':
                        df = ak.stock_zh_a_hist_min_em(
                            symbol=stock_code,
                            start_date=start_date.replace('-', ''),
                            end_date=end_date.replace('-', ''),
                            period="1"
                        )
                    elif timeframe == 'daily':
                        df = ak.stock_zh_a_hist(symbol=stock_code, period="daily", 
                                               start_date=start_date.replace('-', ''),
                                               end_date=end_date.replace('-', ''))
                    
                    if df is not None and not df.empty:
                        break
                        
                except Exception:
                    continue
            
            return df
            
        except Exception as e:
            raise e
    
    def _detect_available_timeframes(self, df: pd.DataFrame) -> List[str]:
        """检测可用的时间框架"""
        timeframes = []
        
        if '时间' in df.columns or 'timestamps' in df.columns:
            time_col = '时间' if '时间' in df.columns else 'timestamps'
            
            # 转换时间列
            df[time_col] = pd.to_datetime(df[time_col])
            
            # 计算时间间隔
            if len(df) > 1:
                time_diff = df[time_col].diff().dropna()
                if not time_diff.empty:
                    avg_interval = time_diff.mean()
                    
                    if avg_interval <= pd.Timedelta(minutes=1):
                        timeframes.append('1min')
                    elif avg_interval <= pd.Timedelta(minutes=5):
                        timeframes.append('5min')
                    elif avg_interval <= pd.Timedelta(hours=1):
                        timeframes.append('1hour')
                    else:
                        timeframes.append('daily')
        
        return timeframes
    
    def get_recent_errors(self, hours: int = 24) -> List[Dict[str, Any]]:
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
                                
                                if (event_time >= cutoff_time and 
                                    event_data['event_type'] in ['download_error', 'test_error'] and 
                                    not event_data.get('success', True)):
                                    errors.append(event_data)
                                    
                            except Exception:
                                continue
        except Exception as e:
            print(f"❌ 获取错误列表失败: {e}")
        
        return errors
    
    def generate_availability_report(self) -> Dict[str, Any]:
        """生成数据源可用性报告"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'data_sources': {},
            'error_statistics': {},
            'recommendations': []
        }
        
        # 分析错误统计
        recent_errors = self.get_recent_errors(hours=72)  # 最近3天
        
        error_stats = {}
        for error in recent_errors:
            data_source = error['data_source']
            error_type = error['error_type']
            
            if data_source not in error_stats:
                error_stats[data_source] = {}
            
            if error_type not in error_stats[data_source]:
                error_stats[data_source][error_type] = 0
            
            error_stats[data_source][error_type] += 1
        
        report['error_statistics'] = error_stats
        
        # 生成建议
        if error_stats.get('akshare'):
            if 'NoneType' in str(error_stats['akshare']):
                report['recommendations'].append({
                    'priority': 'high',
                    'message': 'AKshare API返回NoneType错误，可能需要更新AKshare版本或检查网络连接',
                    'action': '尝试更新AKshare: pip install --upgrade akshare'
                })
        
        return report

# 测试函数
def test_data_source_availability():
    """测试数据源可用性"""
    tracker = DataSourceTracker()
    
    # 测试不同时间段
    test_cases = [
        {
            'symbol': '588000.SH',
            'timeframe': '1min',
            'start_date': '2025-09-20',
            'end_date': '2025-09-27'
        },
        {
            'symbol': '000001.SH',  # 上证指数
            'timeframe': 'daily',
            'start_date': '2025-01-01',
            'end_date': '2025-09-27'
        },
        {
            'symbol': '000300.SH',  # 沪深300
            'timeframe': 'daily',
            'start_date': '2025-01-01',
            'end_date': '2025-09-27'
        }
    ]
    
    print("🔍 测试数据源可用性...")
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📊 测试用例 {i}: {test_case['symbol']} ({test_case['timeframe']})")
        
        result = tracker.test_data_source(
            data_source='akshare',
            symbol=test_case['symbol'],
            timeframe=test_case['timeframe'],
            start_date=test_case['start_date'],
            end_date=test_case['end_date']
        )
        
        if result['success']:
            print(f"✅ 成功获取数据: {result['data_count']} 条记录")
            print(f"⏱️  耗时: {result['duration_ms']:.2f}ms")
            print(f"📈 可用时间框架: {result['available_timeframes']}")
        else:
            print(f"❌ 获取数据失败: {result['error']}")
    
    # 生成报告
    report = tracker.generate_availability_report()
    
    print(f"\n📋 数据源可用性报告:")
    print(f"生成时间: {report['generated_at']}")
    
    if report['error_statistics']:
        print(f"\n⚠️  错误统计:")
        for data_source, errors in report['error_statistics'].items():
            print(f"  {data_source}:")
            for error_type, count in errors.items():
                print(f"    {error_type}: {count} 次")
    
    if report['recommendations']:
        print(f"\n💡 建议:")
        for rec in report['recommendations']:
            print(f"  [{rec['priority'].upper()}] {rec['message']}")
            print(f"    操作: {rec['action']}")

if __name__ == "__main__":
    test_data_source_availability()