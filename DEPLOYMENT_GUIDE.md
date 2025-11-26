# 部署指南

本文档详细说明如何在云平台（CCE）上部署本Web应用。

## 一、准备工作

### 1.1 环境要求

- 云平台账号（华为云、阿里云、腾讯云等）
- CCE（云容器引擎）集群已创建
- kubectl已安装并配置
- Docker已安装（用于构建镜像）
- 容器镜像服务（SWR/ACR/CCR等）账号

### 1.2 本地环境准备

```bash
# 安装kubectl
# Windows: 下载kubectl.exe并添加到PATH
# Linux/Mac: 
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/

# 配置kubectl连接CCE集群
# 在云平台控制台下载kubeconfig文件
export KUBECONFIG=/path/to/kubeconfig.yaml
```

## 二、构建和推送镜像

### 2.1 构建Docker镜像

```bash
# 在项目根目录
docker build -t webapp:latest .
```

### 2.2 推送到镜像仓库

以华为云SWR为例：

```bash
# 登录SWR
docker login swr.cn-north-4.myhuaweicloud.com
# 输入用户名和密码（在SWR控制台获取）

# 打标签（替换为你的组织名）
docker tag webapp:latest swr.cn-north-4.myhuaweicloud.com/your-org/webapp:v1.0

# 推送镜像
docker push swr.cn-north-4.myhuaweicloud.com/your-org/webapp:v1.0
```

其他云平台：
- 阿里云ACR: `registry.cn-hangzhou.aliyuncs.com/your-namespace/webapp:v1.0`
- 腾讯云CCR: `ccr.ccs.tencentyun.com/your-namespace/webapp:v1.0`

### 2.3 更新部署文件

编辑 `k8s/webapp-deployment.yaml`，更新镜像地址：

```yaml
image: swr.cn-north-4.myhuaweicloud.com/your-org/webapp:v1.0
imagePullPolicy: Always  # 或 IfNotPresent
```

## 三、配置数据库

### 3.1 选择数据库方案

**方案1：使用云数据库RDS（推荐生产环境）**

1. 在云平台创建RDS MySQL实例
2. 记录连接信息（主机、端口、用户名、密码）
3. 更新 `k8s/configmap.yaml` 和 `k8s/secret.yaml`

**方案2：在K8s中部署MySQL（适合测试环境）**

使用提供的 `k8s/mysql-deployment.yaml`

### 3.2 配置数据库连接

编辑 `k8s/configmap.yaml`：

```yaml
data:
  DB_HOST: "your-rds-host"  # RDS地址或mysql-service
  DB_USER: "your_db_user"
  DB_NAME: "webapp_db"
```

编辑 `k8s/secret.yaml`：

```yaml
stringData:
  DB_PASSWORD: "your_secure_password"
```

## 四、部署到Kubernetes

### 4.1 创建命名空间

```bash
kubectl apply -f k8s/namespace.yaml
```

### 4.2 创建配置和密钥

```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
```

### 4.3 部署MySQL（如果使用K8s部署）

```bash
kubectl apply -f k8s/mysql-deployment.yaml

# 等待MySQL就绪
kubectl wait --for=condition=ready pod -l app=mysql -n webapp --timeout=300s
```

### 4.4 部署Web应用

```bash
kubectl apply -f k8s/webapp-deployment.yaml

# 查看部署状态
kubectl get deployment webapp -n webapp
kubectl get pods -l app=webapp -n webapp
```

### 4.5 配置负载均衡

#### 方式1：使用LoadBalancer Service

编辑 `k8s/webapp-deployment.yaml`，修改Service类型：

```yaml
apiVersion: v1
kind: Service
metadata:
  name: webapp-service
  namespace: webapp
spec:
  type: LoadBalancer  # 改为LoadBalancer
  selector:
    app: webapp
  ports:
  - port: 80
    targetPort: 5000
```

然后应用：

```bash
kubectl apply -f k8s/webapp-deployment.yaml
```

获取外部IP：

```bash
kubectl get svc webapp-service -n webapp
```

#### 方式2：使用Ingress

```bash
# 确保已安装Ingress Controller
kubectl apply -f k8s/ingress.yaml

# 查看Ingress
kubectl get ingress -n webapp
```

### 4.6 配置自动伸缩

```bash
kubectl apply -f k8s/hpa.yaml

# 查看HPA状态
kubectl get hpa -n webapp
kubectl describe hpa webapp-hpa -n webapp
```

## 五、验证部署

### 5.1 检查Pod状态

```bash
kubectl get pods -n webapp
# 所有Pod应该显示Running状态
```

### 5.2 检查服务

```bash
kubectl get svc -n webapp
```

### 5.3 测试应用

```bash
# 端口转发（临时测试）
kubectl port-forward svc/webapp-service 8080:80 -n webapp

# 在浏览器访问 http://localhost:8080
# 或使用curl
curl http://localhost:8080/api/health
```

### 5.4 查看日志

```bash
# 查看应用日志
kubectl logs -f deployment/webapp -n webapp

# 查看特定Pod日志
kubectl logs <pod-name> -n webapp
```

## 六、压力测试

### 6.1 准备测试环境

```bash
cd stress_test
pip install -r requirements.txt
pip install -r requirements_analysis.txt
```

### 6.2 运行压力测试

```bash
# 获取应用访问地址
APP_URL=$(kubectl get svc webapp-service -n webapp -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
# 或使用Ingress地址

# 运行测试
python stress_test.py --url http://$APP_URL --workers 10 --duration 60 --output test_result.json
```

### 6.3 分析结果

```bash
python analyze_results.py test_result.json
```

### 6.4 观察自动伸缩

在压力测试期间，观察HPA的自动伸缩：

```bash
# 实时查看HPA
watch kubectl get hpa -n webapp

# 查看Pod数量变化
watch kubectl get pods -n webapp
```

## 七、监控和维护

### 7.1 资源监控

```bash
# 查看Pod资源使用
kubectl top pods -n webapp

# 查看节点资源
kubectl top nodes
```

### 7.2 扩缩容调整

手动调整副本数：

```bash
kubectl scale deployment webapp --replicas=5 -n webapp
```

修改HPA配置：

```bash
kubectl edit hpa webapp-hpa -n webapp
```

### 7.3 更新应用

```bash
# 构建新镜像
docker build -t webapp:v1.1 .

# 推送新镜像
docker push swr.cn-north-4.myhuaweicloud.com/your-org/webapp:v1.1

# 更新部署
kubectl set image deployment/webapp webapp=swr.cn-north-4.myhuaweicloud.com/your-org/webapp:v1.1 -n webapp

# 查看滚动更新状态
kubectl rollout status deployment/webapp -n webapp
```

### 7.4 回滚

```bash
# 查看历史版本
kubectl rollout history deployment/webapp -n webapp

# 回滚到上一版本
kubectl rollout undo deployment/webapp -n webapp

# 回滚到指定版本
kubectl rollout undo deployment/webapp --to-revision=2 -n webapp
```

## 八、故障排查

### 8.1 Pod无法启动

```bash
# 查看Pod详情
kubectl describe pod <pod-name> -n webapp

# 查看事件
kubectl get events -n webapp --sort-by='.lastTimestamp'
```

常见原因：
- 镜像拉取失败：检查镜像地址和权限
- 资源不足：检查节点资源
- 配置错误：检查ConfigMap和Secret

### 8.2 应用无法访问

```bash
# 检查Service
kubectl describe svc webapp-service -n webapp

# 检查Endpoint
kubectl get endpoints webapp-service -n webapp

# 测试Pod内部连接
kubectl exec -it <pod-name> -n webapp -- curl http://localhost:5000/api/health
```

### 8.3 数据库连接问题

```bash
# 检查数据库Pod（如果使用K8s部署）
kubectl get pods -l app=mysql -n webapp

# 查看数据库日志
kubectl logs <mysql-pod-name> -n webapp

# 测试数据库连接
kubectl exec -it <webapp-pod-name> -n webapp -- python -c "from app import db; print(db.engine.url)"
```

## 九、安全建议

1. **使用Secret管理敏感信息**：不要将密码硬编码在配置文件中
2. **启用TLS**：在生产环境使用HTTPS
3. **网络策略**：配置NetworkPolicy限制Pod间通信
4. **资源限制**：设置合理的资源请求和限制
5. **镜像安全**：使用官方基础镜像，定期更新

## 十、成本优化

1. **合理设置副本数**：根据实际负载调整
2. **使用节点亲和性**：将Pod调度到合适的节点
3. **资源请求优化**：根据实际使用情况调整
4. **使用Spot实例**：对于非关键工作负载

## 总结

通过以上步骤，您已经完成了：
- ✅ Docker镜像构建和推送
- ✅ Kubernetes集群部署
- ✅ 负载均衡配置
- ✅ 自动伸缩配置
- ✅ 压力测试和监控

应用现在已具备高可用、可扩展的特性，能够应对不同负载情况。


