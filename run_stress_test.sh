#!/bin/bash
# 压力测试脚本

set -e

# 配置
APP_URL=${1:-"http://localhost:5000"}
WORKERS=${2:-10}
DURATION=${3:-60}

echo "开始压力测试..."
echo "目标URL: ${APP_URL}"
echo "并发数: ${WORKERS}"
echo "持续时间: ${DURATION}秒"
echo ""

cd stress_test

# 安装依赖
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt

# 运行测试
OUTPUT_FILE="stress_test_result_${WORKERS}workers.json"
python stress_test.py --url ${APP_URL} --workers ${WORKERS} --duration ${DURATION} --output ${OUTPUT_FILE}

# 分析结果
if [ -f "requirements_analysis.txt" ]; then
    pip install -q -r requirements_analysis.txt
    python analyze_results.py ${OUTPUT_FILE}
fi

echo ""
echo "测试完成！结果文件: ${OUTPUT_FILE}"


