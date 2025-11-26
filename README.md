# 云平台高可用Web应用部署项目

## 项目概述

本项目是一个完整的任务管理Web应用，基于云平台实现高可用部署。应用采用Flask框架开发，支持任务创建、更新、删除等完整功能，并通过Docker容器化、Kubernetes编排实现分布式部署和弹性伸缩。

## 项目结构

```
CloudComputing/
├── app.py                      # Flask应用主文件
├── requirements.txt            # Python依赖
├── Dockerfile                  # Docker镜像构建文件
├── docker-compose.yml          # Docker Compose配置（本地开发）
├── init.sql                    # 数据库初始化脚本
├── templates/
│   └── index.html              # 前端页面
├── k8s/                        # Kubernetes部署配置
│   ├── namespace.yaml          # 命名空间
│   ├── configmap.yaml          # 配置映射
│   ├── secret.yaml             # 密钥配置
│   ├── mysql-deployment.yaml   # MySQL部署
│   ├── webapp-deployment.yaml  # Web应用部署
│   ├── ingress.yaml            # 入口配置
│   └── hpa.yaml                # 水平自动伸缩配置
├── stress_test/                # 压力测试工具
│   ├── stress_test.py          # 压力测试脚本
│   ├── analyze_results.py      # 结果分析脚本
│   ├── requirements.txt        # 测试工具依赖
│   └── requirements_analysis.txt
└── README.md                   # 项目文档

```

## 功能特性

### 1. Web应用功能
- ✅ 任务创建、查看、更新、删除
- ✅ 任务状态管理（待处理、进行中、已完成）
- ✅ 响应式前端界面
- ✅ RESTful API接口
- ✅ 健康检查接口

### 2. 数据库支持
- ✅ MySQL数据库
- ✅ SQLAlchemy ORM
- ✅ 数据库连接池
- ✅ 自动表结构创建

### 3. 容器化部署
- ✅ Dockerfile构建应用镜像
- ✅ Docker Compose本地开发环境
- ✅ 多阶段构建优化

### 4. 云平台部署
- ✅ Kubernetes部署配置
- ✅ 负载均衡（Service + Ingress）
- ✅ 水平自动伸缩（HPA）
- ✅ 健康检查和就绪探针
- ✅ 资源限制和请求配置

### 5. 压力测试
- ✅ 多并发压力测试
- ✅ 资源消耗监控
- ✅ 响应时间统计
- ✅ 结果可视化分析

## 快速开始

### 前置要求

- Python 3.9+
- Docker & Docker Compose
- Kubernetes集群（或CCE云容器引擎）
- kubectl命令行工具

### 本地开发环境

#### 1. 使用Docker Compose启动

```bash
# 构建并启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f webapp

# 停止服务
docker-compose down
```

应用将在 `http://localhost:5000` 访问。

#### 2. 手动启动

```bash
# 安装依赖
pip install -r requirements.txt

# 启动MySQL（需要先安装MySQL或使用Docker）
# 设置环境变量
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=webapp_db

# 运行应用
python app.py
```

### 构建Docker镜像

```bash
# 构建镜像
docker build -t webapp:latest .

# 运行容器
docker run -d \
  -p 5000:5000 \
  -e DB_HOST=your_db_host \
  -e DB_USER=your_db_user \
  -e DB_PASSWORD=your_db_password \
  -e DB_NAME=webapp_db \
  webapp:latest
```

### Kubernetes部署（CCE）

#### 1. 准备镜像

将应用镜像推送到容器镜像仓库：

```bash
# 登录镜像仓库（以华为云SWR为例）
docker login swr.cn-east-3.myhuaweicloud.com

# 打标签
docker tag webapp:latest swr.cn-east-3.myhuaweicloud.com/your-namespace/webapp:latest

# 推送镜像
docker push swr.cn-east-3.myhuaweicloud.com/your-namespace/webapp:latest
```

#### 2. 修改配置

编辑 `k8s/webapp-deployment.yaml`，更新镜像地址：

```yaml
image: swr.cn-east-3.myhuaweicloud.com/your-namespace/webapp:latest
```

#### 3. 部署到Kubernetes

```bash
# 创建命名空间
kubectl apply -f k8s/namespace.yaml

# 创建配置和密钥
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml

# 部署MySQL
kubectl apply -f k8s/mysql-deployment.yaml

# 等待MySQL就绪
kubectl wait --for=condition=ready pod -l app=mysql -n webapp --timeout=300s

# 部署Web应用
kubectl apply -f k8s/webapp-deployment.yaml

# 配置入口（可选，根据实际环境调整）
kubectl apply -f k8s/ingress.yaml

# 配置水平自动伸缩
kubectl apply -f k8s/hpa.yaml
```

#### 4. 验证部署

```bash
# 查看Pod状态
kubectl get pods -n webapp

# 查看Service
kubectl get svc -n webapp

# 查看HPA状态
kubectl get hpa -n webapp

# 查看应用日志
kubectl logs -f deployment/webapp -n webapp
```

#### 5. 访问应用

```bash
# 端口转发（临时访问）
kubectl port-forward svc/webapp-service 8080:80 -n webapp

# 然后在浏览器访问 http://localhost:8080
```

或通过Ingress配置的域名访问。

## 压力测试

### 安装测试工具依赖

```bash
cd stress_test
pip install -r requirements.txt
pip install -r requirements_analysis.txt
```

### 运行压力测试

```bash
# 基础测试（10并发，60秒）
python stress_test.py --url http://localhost:5000 --workers 10 --duration 60

# 高并发测试
python stress_test.py --url http://your-app-url --workers 50 --duration 120 --output result_50workers.json

# 低并发测试
python stress_test.py --url http://your-app-url --workers 5 --duration 60 --output result_5workers.json
```

### 分析测试结果

```bash
# 分析单个结果
python analyze_results.py result_50workers.json

# 对比多个测试结果
python analyze_results.py result_5workers.json --compare result_50workers.json
```

分析脚本会生成以下文件：
- `response_time_dist.png` - 响应时间分布图
- `resource_usage.png` - 资源使用情况图
- `qps_comparison.png` - QPS对比图（多结果对比时）
- `test_summary.txt` - 文本摘要报告

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DB_HOST | 数据库主机地址 | localhost |
| DB_USER | 数据库用户名 | root |
| DB_PASSWORD | 数据库密码 | password |
| DB_NAME | 数据库名称 | webapp_db |

### Kubernetes配置要点

1. **资源限制**：在 `webapp-deployment.yaml` 中配置了CPU和内存的请求和限制
2. **健康检查**：配置了liveness和readiness探针
3. **自动伸缩**：HPA配置了基于CPU和内存的自动伸缩，副本数范围2-10
4. **持久化存储**：MySQL使用PVC进行数据持久化

### 高可用配置

- **多副本部署**：Web应用默认3个副本，通过Service实现负载均衡
- **健康检查**：自动检测不健康的Pod并重启
- **自动伸缩**：根据CPU和内存使用率自动调整副本数
- **数据持久化**：MySQL数据存储在PVC中，Pod重启数据不丢失

## 监控和日志

### 查看应用日志

```bash
# Kubernetes环境
kubectl logs -f deployment/webapp -n webapp

# Docker Compose环境
docker-compose logs -f webapp
```

### 监控资源使用

```bash
# 查看Pod资源使用
kubectl top pods -n webapp

# 查看节点资源使用
kubectl top nodes
```

### 健康检查

访问 `/api/health` 端点查看应用和数据库健康状态：

```bash
curl http://your-app-url/api/health
```

## 故障排查

### 常见问题

1. **数据库连接失败**
   - 检查数据库服务是否运行
   - 验证环境变量配置
   - 检查网络连接和防火墙规则

2. **Pod无法启动**
   - 查看Pod日志：`kubectl logs <pod-name> -n webapp`
   - 检查镜像是否正确拉取
   - 验证资源配置是否足够

3. **应用无法访问**
   - 检查Service配置
   - 验证Ingress配置（如果使用）
   - 检查防火墙和网络策略

## 项目总结

### 实现的功能

✅ **完整的Web应用**：包含前端界面和后台API，功能完整
✅ **数据库支持**：MySQL数据库，支持数据持久化
✅ **Docker容器化**：通过Dockerfile构建应用镜像
✅ **Kubernetes部署**：完整的K8s配置文件，支持CCE部署
✅ **负载均衡**：通过Service和Ingress实现
✅ **弹性伸缩**：HPA自动伸缩配置
✅ **压力测试**：完整的压力测试工具和结果分析

### 技术栈

- **后端**：Flask, SQLAlchemy, Gunicorn
- **前端**：HTML, CSS, JavaScript
- **数据库**：MySQL 8.0
- **容器化**：Docker
- **编排**：Kubernetes
- **监控**：压力测试工具，资源监控

### 部署架构

```
Internet
   |
   v
Ingress (负载均衡)
   |
   v
Service (ClusterIP)
   |
   v
WebApp Pods (3个副本，可自动伸缩)
   |
   v
MySQL Service
   |
   v
MySQL Pod (单副本，数据持久化)
```

## 许可证

本项目仅用于学习和演示目的。

## 联系方式

如有问题或建议，请提交Issue。

