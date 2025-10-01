"""
修复后的AKShare实现
基于官方文档和最佳实践，包含错误处理和重试机制
"""

import akshare as ak
import pandas as pd
import datetime
import os
import time
import requests
from typing import Optional, Dict, Any
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AKShareFixed:
    """修复后的AKShare数据下载类"""
    
    def __init__(self, max_retries: int = 3, retry_delay: float = 2.0):
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.session = requests.Session()
        
        # 配置请求头，模拟浏览器行为
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive'
        })
    
    def download_with_retry(self, api_func, *args, **kwargs) -> Optional[pd.DataFrame]:
        """带重试机制的数据下载"""
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"尝试 {attempt + 1}/{self.max_retries}: {api_func.__name__}")
                
                # 调用API函数
                result = api_func(*args, **kwargs)
                
                if result is not None and not result.empty:
                    logger.info(f"✅ 下载成功，记录数: {len(result)}")
                    return result
                else:
                    logger.warning(f"⚠️  数据为空")
                    
            except Exception as e:
                logger.error(f"❌ 尝试 {attempt + 1} 失败: {e}")
                
                # 如果不是最后一次尝试，等待后重试
                if attempt < self.max_retries - 1:
                    logger.info(f"等待 {self.retry_delay} 秒后重试...")
                    time.sleep(self.retry_delay)
                    continue
                else:
                    logger.error(f"❌ 所有重试都失败")
                    return None
        
        return None
    
    def get_stock_daily_data(self, symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """获取股票日线数据"""
        
        # 清理股票代码格式
        clean_symbol = self._clean_symbol(symbol)
        
        logger.info(f"📊 下载股票日线数据: {symbol} -> {clean_symbol}")
        
        return self.download_with_retry(
            ak.stock_zh_a_hist,
            symbol=clean_symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="hfq"  # 后复权
        )
    
    def get_index_daily_data(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取指数日线数据"""
        
        logger.info(f"📈 下载指数日线数据: {symbol}")
        
        return self.download_with_retry(
            ak.stock_zh_index_daily,
            symbol=symbol
        )
    
    def get_stock_minute_data(self, symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """获取股票分钟数据"""
        
        # 清理股票代码格式
        clean_symbol = self._clean_symbol(symbol)
        
        logger.info(f"⏱️  下载股票分钟数据: {symbol} -> {clean_symbol}")
        
        return self.download_with_retry(
            ak.stock_zh_a_hist_min_em,
            symbol=clean_symbol,
            start_date=start_date,
            end_date=end_date,
            period="1",
            adjust="hfq"  # 后复权
        )
    
    def get_realtime_data(self, data_type: str = "stock") -> Optional[pd.DataFrame]:
        """获取实时数据"""
        
        logger.info(f"📡 下载实时数据: {data_type}")
        
        if data_type == "stock":
            return self.download_with_retry(ak.stock_zh_a_spot_em)
        elif data_type == "etf":
            return self.download_with_retry(ak.fund_etf_spot_em)
        elif data_type == "index":
            return self.download_with_retry(ak.stock_zh_index_spot_em)
        else:
            logger.error(f"❌ 不支持的数据类型: {data_type}")
            return None
    
    def get_etf_daily_data(self, symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """获取ETF日线数据"""
        
        # ETF数据需要特殊处理
        logger.info(f"💰 下载ETF日线数据: {symbol}")
        
        # 先尝试股票历史数据API
        result = self.get_stock_daily_data(symbol, start_date, end_date)
        
        if result is not None:
            return result
        
        # 如果失败，尝试其他方法
        logger.info("🔄 尝试ETF特定API...")
        
        # 获取ETF列表
        try:
            etf_list = ak.fund_etf_category_sina(symbol="ETF基金")
            if not etf_list.empty:
                # 查找匹配的ETF
                target_etf = etf_list[etf_list['代码'].str.contains(symbol.replace('.SH', '').replace('.SZ', ''), na=False)]
                if not target_etf.empty:
                    logger.info(f"🎯 找到ETF: {target_etf['名称'].iloc[0]}")
                    # 使用正确的代码重新尝试
                    return self.get_stock_daily_data(target_etf['代码'].iloc[0], start_date, end_date)
        except Exception as e:
            logger.error(f"❌ ETF列表获取失败: {e}")
        
        return None
    
    def _clean_symbol(self, symbol: str) -> str:
        """清理股票代码格式"""
        
        # 移除交易所后缀
        clean_symbol = symbol.replace('.SH', '').replace('.SZ', '')
        
        # 如果是ETF，可能需要特殊处理
        if symbol.startswith('588'):
            # ETF代码通常不需要特殊处理
            pass
        
        return clean_symbol
    
    def test_all_apis(self):
        """测试所有API"""
        
        logger.info("🚀 开始测试所有AKShare API")
        
        test_cases = [
            {
                'name': '股票日线数据',
                'func': self.get_stock_daily_data,
                'args': ['000001', '20240101', '20240110']
            },
            {
                'name': '指数日线数据', 
                'func': self.get_index_daily_data,
                'args': ['sh000001']
            },
            {
                'name': 'ETF日线数据',
                'func': self.get_etf_daily_data, 
                'args': ['588000', '20240101', '20240110']
            }
        ]
        
        results = {}
        
        for test_case in test_cases:
            logger.info(f"\n{'='*50}")
            logger.info(f"测试: {test_case['name']}")
            logger.info(f"{'='*50}")
            
            try:
                result = test_case['func'](*test_case['args'])
                if result is not None and not result.empty:
                    results[test_case['name']] = {
                        'status': '成功',
                        'records': len(result),
                        'columns': result.columns.tolist()
                    }
                    logger.info(f"✅ {test_case['name']}: 成功获取 {len(result)} 条记录")
                else:
                    results[test_case['name']] = {
                        'status': '失败',
                        'records': 0,
                        'columns': []
                    }
                    logger.warning(f"⚠️  {test_case['name']}: 数据为空")
            except Exception as e:
                results[test_case['name']] = {
                    'status': '错误',
                    'error': str(e),
                    'records': 0,
                    'columns': []
                }
                logger.error(f"❌ {test_case['name']}: {e}")
        
        # 生成测试报告
        logger.info(f"\n{'='*60}")
        logger.info("📊 测试报告")
        logger.info(f"{'='*60}")
        
        for test_name, result in results.items():
            status_icon = '✅' if result['status'] == '成功' else '❌' if result['status'] == '错误' else '⚠️ '
            logger.info(f"{status_icon} {test_name}: {result['status']}")
            if result['status'] == '成功':
                logger.info(f"   记录数: {result['records']}")
                logger.info(f"   列名: {result['columns'][:5]}...")
            elif result['status'] == '错误':
                logger.info(f"   错误: {result['error']}")
        
        return results

def main():
    """主函数"""
    
    # 创建修复后的AKShare实例
    akshare_fixed = AKShareFixed(max_retries=3, retry_delay=2.0)
    
    # 测试所有API
    results = akshare_fixed.test_all_apis()
    
    # 根据测试结果提供建议
    successful_apis = [name for name, result in results.items() if result['status'] == '成功']
    failed_apis = [name for name, result in results.items() if result['status'] != '成功']
    
    logger.info(f"\n💡 建议:")
    logger.info(f"成功API: {len(successful_apis)} 个")
    logger.info(f"失败API: {len(failed_apis)} 个")
    
    if successful_apis:
        logger.info("✅ 可用的数据源:")
        for api in successful_apis:
            logger.info(f"   - {api}")
    
    if failed_apis:
        logger.info("❌ 需要修复的数据源:")
        for api in failed_apis:
            logger.info(f"   - {api}")
        
        logger.info("\n🔧 修复建议:")
        logger.info("1. 检查网络连接")
        logger.info("2. 更新AKShare到最新版本")
        logger.info("3. 尝试使用代理或VPN")
        logger.info("4. 检查数据源是否维护中")

if __name__ == "__main__":
    main()