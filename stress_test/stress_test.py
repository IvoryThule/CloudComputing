#!/usr/bin/env python3
"""
Web应用压力测试脚本
支持不同并发级别的压力测试，并收集资源消耗数据
"""

import requests
import time
import threading
import statistics
from datetime import datetime
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import psutil
import os

class StressTest:
    def __init__(self, base_url, max_workers=10, duration=60):
        self.base_url = base_url.rstrip('/')
        self.max_workers = max_workers
        self.duration = duration
        self.results = {
            'requests': [],
            'errors': [],
            'start_time': None,
            'end_time': None,
            'metrics': []
        }
        self.running = False
        self.request_count = 0
        self.error_count = 0
        self.lock = threading.Lock()

    def make_request(self, endpoint='/api/tasks'):
        """发送单个HTTP请求"""
        start_time = time.time()
        try:
            response = requests.get(
                f"{self.base_url}{endpoint}",
                timeout=10
            )
            elapsed = time.time() - start_time
            status_code = response.status_code
            
            with self.lock:
                self.request_count += 1
                if status_code >= 400:
                    self.error_count += 1
                    self.results['errors'].append({
                        'time': elapsed,
                        'status': status_code,
                        'error': f'HTTP {status_code}'
                    })
                else:
                    self.results['requests'].append({
                        'time': elapsed,
                        'status': status_code
                    })
            
            return {
                'success': status_code < 400,
                'elapsed': elapsed,
                'status': status_code
            }
        except Exception as e:
            elapsed = time.time() - start_time
            with self.lock:
                self.request_count += 1
                self.error_count += 1
                self.results['errors'].append({
                    'time': elapsed,
                    'error': str(e)
                })
            return {
                'success': False,
                'elapsed': elapsed,
                'error': str(e)
            }

    def worker(self, endpoint):
        """工作线程函数"""
        while self.running:
            self.make_request(endpoint)

    def collect_metrics(self):
        """收集系统资源指标"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'timestamp': datetime.now().isoformat(),
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_used_mb': memory.used / (1024 * 1024),
                'memory_total_mb': memory.total / (1024 * 1024),
                'disk_percent': disk.percent,
                'request_count': self.request_count,
                'error_count': self.error_count
            }
        except Exception as e:
            print(f"收集指标时出错: {e}")
            return None

    def run(self, endpoint='/api/tasks'):
        """运行压力测试"""
        print(f"开始压力测试...")
        print(f"目标URL: {self.base_url}")
        print(f"并发数: {self.max_workers}")
        print(f"持续时间: {self.duration}秒")
        print("-" * 50)

        self.running = True
        self.results['start_time'] = datetime.now().isoformat()
        
        # 启动工作线程
        threads = []
        for _ in range(self.max_workers):
            t = threading.Thread(target=self.worker, args=(endpoint,))
            t.daemon = True
            t.start()
            threads.append(t)

        # 定期收集指标
        metrics_interval = 5  # 每5秒收集一次
        start_time = time.time()
        metrics_thread = threading.Thread(target=self._collect_metrics_loop, args=(start_time,))
        metrics_thread.daemon = True
        metrics_thread.start()

        # 等待指定时间
        time.sleep(self.duration)
        
        self.running = False
        
        # 等待所有线程完成
        for t in threads:
            t.join(timeout=1)
        
        self.results['end_time'] = datetime.now().isoformat()
        
        return self.results

    def _collect_metrics_loop(self, start_time):
        """循环收集指标"""
        while self.running:
            metrics = self.collect_metrics()
            if metrics:
                self.results['metrics'].append(metrics)
            time.sleep(5)

    def generate_report(self):
        """生成测试报告"""
        if not self.results['requests']:
            print("没有成功的请求数据")
            return

        request_times = [r['time'] for r in self.results['requests']]
        
        total_requests = self.request_count
        total_errors = self.error_count
        success_requests = len(self.results['requests'])
        
        report = {
            'summary': {
                'total_requests': total_requests,
                'successful_requests': success_requests,
                'failed_requests': total_errors,
                'success_rate': (success_requests / total_requests * 100) if total_requests > 0 else 0,
                'duration_seconds': self.duration,
                'requests_per_second': total_requests / self.duration if self.duration > 0 else 0
            },
            'response_time': {
                'min': min(request_times),
                'max': max(request_times),
                'mean': statistics.mean(request_times),
                'median': statistics.median(request_times),
                'p95': self._percentile(request_times, 95),
                'p99': self._percentile(request_times, 99)
            },
            'metrics': self.results['metrics']
        }
        
        return report

    def _percentile(self, data, percentile):
        """计算百分位数"""
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Web应用压力测试工具')
    parser.add_argument('--url', default='http://localhost:5000', help='目标URL')
    parser.add_argument('--workers', type=int, default=10, help='并发线程数')
    parser.add_argument('--duration', type=int, default=60, help='测试持续时间（秒）')
    parser.add_argument('--output', default='stress_test_result.json', help='输出文件')
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("Web应用压力测试工具")
    print("=" * 50)
    
    tester = StressTest(args.url, args.workers, args.duration)
    results = tester.run()
    report = tester.generate_report()
    
    # 打印报告
    print("\n" + "=" * 50)
    print("测试结果摘要")
    print("=" * 50)
    print(f"总请求数: {report['summary']['total_requests']}")
    print(f"成功请求: {report['summary']['successful_requests']}")
    print(f"失败请求: {report['summary']['failed_requests']}")
    print(f"成功率: {report['summary']['success_rate']:.2f}%")
    print(f"QPS (每秒请求数): {report['summary']['requests_per_second']:.2f}")
    print(f"\n响应时间统计:")
    print(f"  最小: {report['response_time']['min']:.3f}秒")
    print(f"  最大: {report['response_time']['max']:.3f}秒")
    print(f"  平均: {report['response_time']['mean']:.3f}秒")
    print(f"  中位数: {report['response_time']['median']:.3f}秒")
    print(f"  P95: {report['response_time']['p95']:.3f}秒")
    print(f"  P99: {report['response_time']['p99']:.3f}秒")
    
    # 保存结果
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump({
            'test_config': {
                'url': args.url,
                'workers': args.workers,
                'duration': args.duration
            },
            'report': report,
            'raw_results': results
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\n详细结果已保存到: {args.output}")
    print("=" * 50)

if __name__ == '__main__':
    main()


