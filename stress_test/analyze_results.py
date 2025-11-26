#!/usr/bin/env python3
"""
分析压力测试结果并生成图表
"""

import json
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
matplotlib.rcParams['axes.unicode_minus'] = False

def load_results(filename):
    """加载测试结果"""
    with open(filename, 'r', encoding='utf-8') as f:
        return json.load(f)

def plot_response_time_distribution(report, output_file='response_time_dist.png'):
    """绘制响应时间分布图"""
    response_times = report['response_time']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    metrics = ['min', 'mean', 'median', 'p95', 'p99', 'max']
    values = [response_times[m] for m in metrics]
    
    bars = ax.bar(metrics, values, color=['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b'])
    ax.set_ylabel('响应时间 (秒)', fontsize=12)
    ax.set_xlabel('统计指标', fontsize=12)
    ax.set_title('响应时间分布统计', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    # 添加数值标签
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.3f}s',
                ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"响应时间分布图已保存: {output_file}")
    plt.close()

def plot_resource_usage(metrics_data, output_file='resource_usage.png'):
    """绘制资源使用情况图"""
    if not metrics_data:
        print("没有资源使用数据")
        return
    
    timestamps = [i * 5 for i in range(len(metrics_data))]  # 每5秒一个数据点
    cpu_values = [m['cpu_percent'] for m in metrics_data]
    memory_values = [m['memory_percent'] for m in metrics_data]
    request_counts = [m['request_count'] for m in metrics_data]
    
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))
    
    # CPU使用率
    axes[0].plot(timestamps, cpu_values, color='#667eea', linewidth=2, marker='o', markersize=4)
    axes[0].set_ylabel('CPU使用率 (%)', fontsize=11)
    axes[0].set_title('CPU使用率随时间变化', fontsize=12, fontweight='bold')
    axes[0].grid(alpha=0.3)
    axes[0].fill_between(timestamps, cpu_values, alpha=0.3, color='#667eea')
    
    # 内存使用率
    axes[1].plot(timestamps, memory_values, color='#764ba2', linewidth=2, marker='s', markersize=4)
    axes[1].set_ylabel('内存使用率 (%)', fontsize=11)
    axes[1].set_title('内存使用率随时间变化', fontsize=12, fontweight='bold')
    axes[1].grid(alpha=0.3)
    axes[1].fill_between(timestamps, memory_values, alpha=0.3, color='#764ba2')
    
    # 请求数累计
    axes[2].plot(timestamps, request_counts, color='#f093fb', linewidth=2, marker='^', markersize=4)
    axes[2].set_xlabel('时间 (秒)', fontsize=11)
    axes[2].set_ylabel('累计请求数', fontsize=11)
    axes[2].set_title('请求数随时间累计', fontsize=12, fontweight='bold')
    axes[2].grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"资源使用情况图已保存: {output_file}")
    plt.close()

def plot_qps_comparison(results_files, output_file='qps_comparison.png'):
    """对比不同测试的QPS"""
    if len(results_files) < 2:
        print("需要至少2个测试结果文件进行对比")
        return
    
    test_names = []
    qps_values = []
    workers = []
    
    for filename in results_files:
        data = load_results(filename)
        report = data['report']
        config = data['test_config']
        
        test_names.append(f"{config['workers']}并发")
        qps_values.append(report['summary']['requests_per_second'])
        workers.append(config['workers'])
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars = ax.bar(test_names, qps_values, color=['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe'])
    ax.set_ylabel('QPS (每秒请求数)', fontsize=12)
    ax.set_xlabel('测试配置', fontsize=12)
    ax.set_title('不同并发级别下的QPS对比', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    # 添加数值标签
    for bar, value in zip(bars, qps_values):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.2f}',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"QPS对比图已保存: {output_file}")
    plt.close()

def generate_summary_report(data, output_file='test_summary.txt'):
    """生成文本摘要报告"""
    report = data['report']
    config = data['test_config']
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("Web应用压力测试报告\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("测试配置:\n")
        f.write(f"  目标URL: {config['url']}\n")
        f.write(f"  并发线程数: {config['workers']}\n")
        f.write(f"  测试时长: {config['duration']}秒\n\n")
        
        f.write("测试结果摘要:\n")
        f.write(f"  总请求数: {report['summary']['total_requests']}\n")
        f.write(f"  成功请求: {report['summary']['successful_requests']}\n")
        f.write(f"  失败请求: {report['summary']['failed_requests']}\n")
        f.write(f"  成功率: {report['summary']['success_rate']:.2f}%\n")
        f.write(f"  QPS: {report['summary']['requests_per_second']:.2f}\n\n")
        
        f.write("响应时间统计:\n")
        rt = report['response_time']
        f.write(f"  最小响应时间: {rt['min']:.3f}秒\n")
        f.write(f"  最大响应时间: {rt['max']:.3f}秒\n")
        f.write(f"  平均响应时间: {rt['mean']:.3f}秒\n")
        f.write(f"  中位数响应时间: {rt['median']:.3f}秒\n")
        f.write(f"  P95响应时间: {rt['p95']:.3f}秒\n")
        f.write(f"  P99响应时间: {rt['p99']:.3f}秒\n\n")
        
        if report.get('metrics'):
            f.write("资源使用情况:\n")
            cpu_values = [m['cpu_percent'] for m in report['metrics']]
            memory_values = [m['memory_percent'] for m in report['metrics']]
            if cpu_values:
                f.write(f"  平均CPU使用率: {sum(cpu_values)/len(cpu_values):.2f}%\n")
                f.write(f"  最大CPU使用率: {max(cpu_values):.2f}%\n")
            if memory_values:
                f.write(f"  平均内存使用率: {sum(memory_values)/len(memory_values):.2f}%\n")
                f.write(f"  最大内存使用率: {max(memory_values):.2f}%\n")
        
        f.write("\n" + "=" * 60 + "\n")
    
    print(f"摘要报告已保存: {output_file}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='分析压力测试结果')
    parser.add_argument('input', help='测试结果JSON文件')
    parser.add_argument('--compare', nargs='+', help='对比多个测试结果文件')
    
    args = parser.parse_args()
    
    data = load_results(args.input)
    report = data['report']
    
    print("生成分析图表...")
    plot_response_time_distribution(report)
    if report.get('metrics'):
        plot_resource_usage(report['metrics'])
    
    if args.compare:
        plot_qps_comparison([args.input] + args.compare)
    
    generate_summary_report(data)
    print("\n分析完成！")

if __name__ == '__main__':
    main()


