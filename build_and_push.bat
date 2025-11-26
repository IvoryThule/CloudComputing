@echo off
REM Docker镜像构建和推送脚本 (Windows版本)

setlocal enabledelayedexpansion

REM 配置变量（请根据实际情况修改）
set REGISTRY=swr.cn-north-4.myhuaweicloud.com
set NAMESPACE=your-namespace
set IMAGE_NAME=webapp
set VERSION=%1
if "%VERSION%"=="" set VERSION=latest

REM 构建镜像
echo 构建Docker镜像...
docker build -t %IMAGE_NAME%:%VERSION% .

REM 打标签
set FULL_IMAGE_NAME=%REGISTRY%/%NAMESPACE%/%IMAGE_NAME%:%VERSION%
echo 打标签: %FULL_IMAGE_NAME%
docker tag %IMAGE_NAME%:%VERSION% %FULL_IMAGE_NAME%

REM 推送镜像
echo 推送镜像到仓库...
docker push %FULL_IMAGE_NAME%

echo 完成！镜像地址: %FULL_IMAGE_NAME%

endlocal


