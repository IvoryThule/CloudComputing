# 项目结构说明

```
CloudComputing/
│
├── app.py                          # Flask应用主文件
├── requirements.txt                # Python依赖包列表
├── Dockerfile                      # Docker镜像构建文件
├── docker-compose.yml              # Docker Compose配置（本地开发）
├── init.sql                        # 数据库初始化脚本
├── .dockerignore                   # Docker构建忽略文件
├── .gitignore                      # Git忽略文件
│
├── templates/                      # 前端模板目录
│   └── index.html                  # 主页面HTML
│
├── k8s/                            # Kubernetes部署配置
│   ├── namespace.yaml              # 命名空间定义
│   ├── configmap.yaml              # 配置映射（非敏感配置）
│   ├── secret.yaml                 # 密钥配置（敏感信息）
│   ├── mysql-deployment.yaml       # MySQL数据库部署配置
│   ├── webapp-deployment.yaml      # Web应用部署配置
│   ├── ingress.yaml                # Ingress入口配置
│   └── hpa.yaml                    # 水平自动伸缩配置
│
├── stress_test/                    # 压力测试工具
│   ├── stress_test.py              # 压力测试主脚本
│   ├── analyze_results.py          # 测试结果分析脚本
│   ├── requirements.txt            # 测试工具依赖
│   └── requirements_analysis.txt   # 分析工具依赖
│
├── 部署脚本/
│   ├── build_and_push.sh           # 镜像构建推送脚本（Linux/Mac）
│   ├── build_and_push.bat          # 镜像构建推送脚本（Windows）
│   ├── deploy.sh                   # K8s部署脚本（Linux/Mac）
│   ├── deploy.bat                   # K8s部署脚本（Windows）
│   └── run_stress_test.sh          # 压力测试脚本（Linux/Mac）
│
└── 文档/
    ├── README.md                   # 项目主文档
    ├── QUICKSTART.md               # 快速开始指南
    ├── DEPLOYMENT_GUIDE.md         # 详细部署指南
    ├── PROJECT_SUMMARY.md          # 项目总结报告
    └── STRUCTURE.md                # 本文件（项目结构说明）
```

## 文件说明

### 核心应用文件

- **app.py**: Flask应用主文件，包含所有路由和业务逻辑
- **requirements.txt**: Python依赖包，包括Flask、SQLAlchemy等
- **templates/index.html**: 前端页面，包含完整的UI和JavaScript交互

### Docker相关

- **Dockerfile**: 定义如何构建应用镜像
- **docker-compose.yml**: 本地开发环境的完整配置（应用+数据库）
- **.dockerignore**: 构建镜像时忽略的文件

### Kubernetes配置

所有K8s配置文件都在 `k8s/` 目录下：

- **namespace.yaml**: 创建独立的命名空间
- **configmap.yaml**: 存储非敏感的配置信息（数据库主机、用户名等）
- **secret.yaml**: 存储敏感信息（数据库密码）
- **mysql-deployment.yaml**: MySQL数据库的Deployment、Service和PVC
- **webapp-deployment.yaml**: Web应用的Deployment和Service
- **ingress.yaml**: 外部访问入口配置
- **hpa.yaml**: 水平自动伸缩策略

### 压力测试

- **stress_test.py**: 多线程压力测试工具，支持自定义并发数和持续时间
- **analyze_results.py**: 分析测试结果，生成图表和报告

### 部署脚本

提供自动化脚本简化部署流程：
- 镜像构建和推送
- Kubernetes一键部署
- 压力测试执行

### 文档

- **README.md**: 项目总览，功能特性，基本使用
- **QUICKSTART.md**: 5分钟快速体验指南
- **DEPLOYMENT_GUIDE.md**: 详细的部署步骤和故障排查
- **PROJECT_SUMMARY.md**: 项目完成情况总结和技术架构

## 使用流程

### 开发阶段
1. 修改 `app.py` 和 `templates/index.html`
2. 使用 `docker-compose.yml` 本地测试
3. 运行 `stress_test/` 进行性能测试

### 构建阶段
1. 使用 `Dockerfile` 构建镜像
2. 使用 `build_and_push.sh` 推送到镜像仓库

### 部署阶段
1. 修改 `k8s/` 目录下的配置文件
2. 使用 `deploy.sh` 或手动执行kubectl命令
3. 验证部署状态

### 运维阶段
1. 使用压力测试工具监控性能
2. 查看K8s资源使用情况
3. 根据HPA自动伸缩情况调整配置

## 关键配置位置

- **数据库连接**: `k8s/configmap.yaml` 和 `k8s/secret.yaml`
- **应用镜像**: `k8s/webapp-deployment.yaml` 中的 `image` 字段
- **副本数量**: `k8s/webapp-deployment.yaml` 中的 `replicas`
- **自动伸缩**: `k8s/hpa.yaml` 中的 `minReplicas` 和 `maxReplicas`
- **资源限制**: `k8s/webapp-deployment.yaml` 中的 `resources` 部分


