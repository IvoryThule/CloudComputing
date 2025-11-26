#!/bin/bash
# Kubernetes部署脚本

set -e

NAMESPACE="webapp"

echo "开始部署到Kubernetes..."

# 检查kubectl是否可用
if ! command -v kubectl &> /dev/null; then
    echo "错误: kubectl未安装或不在PATH中"
    exit 1
fi

# 创建命名空间
echo "创建命名空间..."
kubectl apply -f k8s/namespace.yaml

# 创建配置
echo "创建ConfigMap和Secret..."
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml

# 部署MySQL
echo "部署MySQL..."
kubectl apply -f k8s/mysql-deployment.yaml

# 等待MySQL就绪
echo "等待MySQL就绪..."
kubectl wait --for=condition=ready pod -l app=mysql -n ${NAMESPACE} --timeout=300s || true

# 部署Web应用
echo "部署Web应用..."
kubectl apply -f k8s/webapp-deployment.yaml

# 部署Ingress（可选）
if [ -f "k8s/ingress.yaml" ]; then
    echo "部署Ingress..."
    kubectl apply -f k8s/ingress.yaml
fi

# 部署HPA
echo "部署水平自动伸缩..."
kubectl apply -f k8s/hpa.yaml

# 显示部署状态
echo ""
echo "部署完成！查看状态："
echo "  kubectl get pods -n ${NAMESPACE}"
echo "  kubectl get svc -n ${NAMESPACE}"
echo "  kubectl get hpa -n ${NAMESPACE}"


