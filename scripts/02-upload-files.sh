#!/bin/bash
# 02-upload-files.sh
# 在本机执行：将 prototypes/ 目录上传到服务器
# 使用方式：bash scripts/02-upload-files.sh
# 需要先安装 scp（macOS 自带）

set -e

SERVER="wucan@8.138.131.62"
REMOTE_DIR="/var/www/astory.top/tee"
LOCAL_DIR="$(cd "$(dirname "$0")/../prototypes" && pwd)"

echo "==> 上传文件：${LOCAL_DIR} → ${SERVER}:${REMOTE_DIR}"
scp -r "${LOCAL_DIR}/." "${SERVER}:${REMOTE_DIR}/"

echo "==> 上传完成！"
echo "    访问地址：http://astory.top/tee/"
