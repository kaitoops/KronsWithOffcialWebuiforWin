#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据拉取日志系统
记录股票和ETF数据拉取的详细日志
"""

import os
import json
import pandas as pd
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional, Any

class DataPullLogger:
    """数据拉取日志记录器"""
    
    def __init__(self, log_dir: str = "data_pull_logs"):
        """初始化日志系统"""
        self.log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), log_dir)
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
        
        # 设置日志文件
        self.log_file = os.path.join(self.log_dir, f"data_pull_{datetime.now().strftime('%Y%m%d')}.jsonl")
        
        # 设置日志格式
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(os.path.join(self.log_dir, f"system_{datetime.now().strftime('%Y%m%d')}.log")),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log_data_pull(self, 
                     symbol: str, 
                     data_type: str, 
                     time_range: str,
                     success: bool, 
                     records_pulled: int,
                     records_expected: int,
                     error_message: str = None,
                     details: Dict[str, Any] = None) -> None:
        """记录数据拉取日志"""
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'data_type': data_type,  # 'stock' 或 'etf'
            'time_range': time_range,  # 'recent_minute', 'week_minute', 'month_daily'
            'success': success,
            'records_pulled': records_pulled,
            'records_expected': records_expected,
            'completion_rate': round(records_pulled / records_expected * 100, 2) if records_expected > 0 else 0,
            'error_message': error_message,
            'details': details or {}
        }
        
        # 写入JSONL文件
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        
        # 记录到系统日志
        status = "成功" if success else "失败"
        completion_rate = log_entry['completion_rate']
        
        if success:
            if completion_rate >= 95:
                self.logger.info(f"✅ {data_type.upper()}数据拉取{status}: {symbol} - {time_range} - 拉取{records_pulled}/{records_expected}条记录 ({completion_rate}%)")
            elif completion_rate >= 80:
                self.logger.warning(f"⚠️ {data_type.upper()}数据拉取{status}: {symbol} - {time_range} - 拉取{records_pulled}/{records_expected}条记录 ({completion_rate}%)")
            else:
                self.logger.error(f"❌ {data_type.upper()}数据拉取{status}: {symbol} - {time_range} - 拉取{records_pulled}/{records_expected}条记录 ({completion_rate}%)")
        else:
            self.logger.error(f"❌ {data_type.upper()}数据拉取{status}: {symbol} - {time_range} - 错误: {error_message}")
    
    def get_recent_logs(self, limit: int = 50) -> List[Dict]:
        """获取最近的日志记录"""
        logs = []
        
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()[-limit:]
                for line in lines:
                    try:
                        log_entry = json.loads(line.strip())
                        logs.append(log_entry)
                    except json.JSONDecodeError:
                        continue
        
        return logs[::-1]  # 反转顺序，最新的在前
    
    def get_statistics(self, days: int = 7) -> Dict[str, Any]:
        """获取统计信息"""
        stats = {
            'total_pulls': 0,
            'successful_pulls': 0,
            'failed_pulls': 0,
            'average_completion_rate': 0,
            'by_data_type': {},
            'by_time_range': {},
            'recent_activity': []
        }
        
        # 收集最近几天的日志
        all_logs = []
        for i in range(days):
            date = datetime.now() - timedelta(days=i)
            log_file = os.path.join(self.log_dir, f"data_pull_{date.strftime('%Y%m%d')}.jsonl")
            
            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            log_entry = json.loads(line.strip())
                            all_logs.append(log_entry)
                        except json.JSONDecodeError:
                            continue
        
        if not all_logs:
            return stats
        
        # 计算统计信息
        stats['total_pulls'] = len(all_logs)
        stats['successful_pulls'] = len([log for log in all_logs if log['success']])
        stats['failed_pulls'] = len([log for log in all_logs if not log['success']])
        
        successful_logs = [log for log in all_logs if log['success']]
        if successful_logs:
            stats['average_completion_rate'] = round(
                sum(log['completion_rate'] for log in successful_logs) / len(successful_logs), 2
            )
        
        # 按数据类型统计
        for log in all_logs:
            data_type = log['data_type']
            time_range = log['time_range']
            
            if data_type not in stats['by_data_type']:
                stats['by_data_type'][data_type] = {'total': 0, 'success': 0, 'failed': 0}
            
            if time_range not in stats['by_time_range']:
                stats['by_time_range'][time_range] = {'total': 0, 'success': 0, 'failed': 0}
            
            stats['by_data_type'][data_type]['total'] += 1
            stats['by_time_range'][time_range]['total'] += 1
            
            if log['success']:
                stats['by_data_type'][data_type]['success'] += 1
                stats['by_time_range'][time_range]['success'] += 1
            else:
                stats['by_data_type'][data_type]['failed'] += 1
                stats['by_time_range'][time_range]['failed'] += 1
        
        # 最近活动（最近10条）
        stats['recent_activity'] = all_logs[-10:][::-1]
        
        return stats
    
    def clear_old_logs(self, days_to_keep: int = 30) -> None:
        """清理旧日志"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        for filename in os.listdir(self.log_dir):
            if filename.startswith('data_pull_') and filename.endswith('.jsonl'):
                # 提取日期
                date_str = filename.replace('data_pull_', '').replace('.jsonl', '')
                try:
                    file_date = datetime.strptime(date_str, '%Y%m%d')
                    if file_date < cutoff_date:
                        file_path = os.path.join(self.log_dir, filename)
                        os.remove(file_path)
                        self.logger.info(f"清理旧日志文件: {filename}")
                except ValueError:
                    continue

# 全局日志实例
data_pull_logger = DataPullLogger()

def get_data_pull_logger() -> DataPullLogger:
    """获取全局日志实例"""
    return data_pull_logger