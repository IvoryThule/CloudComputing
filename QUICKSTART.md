# 快速开始指南

## 5分钟快速体验

### 方式一：使用Docker Compose（最简单）

```bash
# 1. 启动所有服务
docker-compose up -d

# 2. 等待服务启动（约30秒）
docker-compose ps

# 3. 访问应用
# 浏览器打开: http://localhost:5000
```

### 方式二：本地Python环境

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动MySQL（需要先安装MySQL或使用Docker）
docker run -d --name mysql \
  -e MYSQL_ROOT_PASSWORD=password \
  -e MYSQL_DATABASE=webapp_db \
  -e MYSQL_USER=webapp_user \
  -e MYSQL_PASSWORD=webapp_password \
  -p 3306:3306 \
  mysql:8.0

# 3. 设置环境变量
export DB_HOST=localhost
export DB_USER=webapp_user
export DB_PASSWORD=webapp_password
export DB_NAME=webapp_db

# 4. 运行应用
python app.py

# 5. 访问应用
# 浏览器打开: http://localhost:5000
```

## 功能测试

1. **创建任务**：在表单中输入任务标题和描述，点击"创建任务"
2. **更新状态**：点击任务卡片上的"进行中"或"完成"按钮
3. **删除任务**：点击"删除"按钮
4. **查看服务器信息**：页面顶部显示当前服务器主机名（多副本部署时会看到不同主机名）

## 压力测试

```bash
# 进入压力测试目录
cd stress_test

# 安装依赖
pip install -r requirements.txt
pip install -r requirements_analysis.txt

# 运行测试（10并发，60秒）
python stress_test.py --url http://localhost:5000 --workers 10 --duration 60

# 分析结果
python analyze_results.py stress_test_result.json
```

## 部署到Kubernetes

### 前提条件
- 已安装kubectl
- 已配置Kubernetes集群连接
- 已构建并推送Docker镜像到镜像仓库

### 快速部署

```bash
# 使用部署脚本（Linux/Mac）
chmod +x deploy.sh
./deploy.sh

# 或使用批处理文件（Windows）
deploy.bat

# 或手动部署
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/mysql-deployment.yaml
kubectl apply -f k8s/webapp-deployment.yaml
kubectl apply -f k8s/ingress.yaml
kubectl apply -f k8s/hpa.yaml
```

### 访问应用

```bash
# 方式1：端口转发
kubectl port-forward svc/webapp-service 8080:80 -n webapp
# 然后访问 http://localhost:8080

# 方式2：通过LoadBalancer IP
kubectl get svc webapp-service -n webapp
# 使用EXTERNAL-IP访问

# 方式3：通过Ingress域名
# 配置hosts文件或使用实际域名
```

## 常见问题

### Q: Docker Compose启动失败？
A: 检查端口3306和5000是否被占用，或修改docker-compose.yml中的端口映射。

### Q: 数据库连接失败？
A: 确保MySQL服务已启动，检查环境变量配置是否正确。

### Q: Kubernetes部署后无法访问？
A: 检查Service和Ingress配置，确保Pod处于Running状态。

### Q: 压力测试报错？
A: 确保应用已启动并可访问，检查URL是否正确。

## 下一步

- 查看 [README.md](README.md) 了解详细功能
- 查看 [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) 了解完整部署流程
- 查看 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 了解项目总结


