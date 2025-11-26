@echo off
REM Kubernetes部署脚本 (Windows版本)

setlocal

set NAMESPACE=webapp

echo 开始部署到Kubernetes...

REM 检查kubectl是否可用
where kubectl >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo 错误: kubectl未安装或不在PATH中
    exit /b 1
)

REM 创建命名空间
echo 创建命名空间...
kubectl apply -f k8s\namespace.yaml

REM 创建配置
echo 创建ConfigMap和Secret...
kubectl apply -f k8s\configmap.yaml
kubectl apply -f k8s\secret.yaml

REM 部署MySQL
echo 部署MySQL...
kubectl apply -f k8s\mysql-deployment.yaml

REM 等待MySQL就绪
echo 等待MySQL就绪...
timeout /t 10 /nobreak >nul
kubectl wait --for=condition=ready pod -l app=mysql -n %NAMESPACE% --timeout=300s

REM 部署Web应用
echo 部署Web应用...
kubectl apply -f k8s\webapp-deployment.yaml

REM 部署Ingress（可选）
if exist "k8s\ingress.yaml" (
    echo 部署Ingress...
    kubectl apply -f k8s\ingress.yaml
)

REM 部署HPA
echo 部署水平自动伸缩...
kubectl apply -f k8s\hpa.yaml

REM 显示部署状态
echo.
echo 部署完成！查看状态：
echo   kubectl get pods -n %NAMESPACE%
echo   kubectl get svc -n %NAMESPACE%
echo   kubectl get hpa -n %NAMESPACE%

endlocal


