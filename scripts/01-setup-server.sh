#!/bin/bash
# 01-setup-server.sh
# 在服务器上执行：安装 Nginx，部署静态文件，配置虚拟主机
# 适用系统：CentOS / RHEL（使用 /etc/nginx/conf.d/ 目录）
# 使用方式：ssh wucan@8.138.131.62 后执行 sudo bash 01-setup-server.sh

set -e

DOMAIN="astory.top"
WEB_ROOT="/var/www/${DOMAIN}"

echo "==> 安装 Nginx"
yum install -y nginx 2>/dev/null || apt-get install -y nginx

echo "==> 创建站点目录"
mkdir -p "${WEB_ROOT}/tee"

echo "==> 写入 Nginx 虚拟主机配置"
cat > /etc/nginx/conf.d/${DOMAIN}.conf <<'EOF'
server {
    listen 80;
    server_name astory.top www.astory.top;

    root /var/www/astory.top;
    index index.html;

    charset utf-8;

    # tee 项目：静态原型稿
    location /tee/ {
        alias /var/www/astory.top/tee/;
        try_files $uri $uri/ =404;
    }

    # 根路径（后续其他项目在此扩展）
    location / {
        try_files $uri $uri/ =404;
    }

    location ~* \.(css|js|png|jpg|jpeg|gif|ico|svg|woff2?)$ {
        expires 7d;
        add_header Cache-Control "public, immutable";
    }

    add_header X-Frame-Options "SAMEORIGIN";
    add_header X-Content-Type-Options "nosniff";

    access_log /var/log/nginx/astory.top.access.log;
    error_log  /var/log/nginx/astory.top.error.log;
}
EOF

echo "==> 检查 Nginx 配置语法"
nginx -t

echo "==> 启动并设置开机自启"
systemctl restart nginx
systemctl enable nginx

echo "==> 完成！"
echo "    tee 项目目录：${WEB_ROOT}/tee"
echo "    访问地址：http://${DOMAIN}/tee/"
