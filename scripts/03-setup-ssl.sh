#!/bin/bash
# 03-setup-ssl.sh
# 在服务器上执行：申请 Let's Encrypt 证书，配置 HTTPS
# 前提：域名 DNS 已解析到本机 IP，且 80 端口可访问
# 使用方式：ssh root@8.138.131.62 后执行 bash 03-setup-ssl.sh

set -e

DOMAIN="astory.top"
EMAIL="admin@astory.top"   # 替换为你的邮箱，用于证书到期提醒

echo "==> 安装 Certbot"
apt-get install -y certbot python3-certbot-nginx

echo "==> 申请证书（自动配置 Nginx）"
certbot --nginx \
  -d "${DOMAIN}" \
  -d "www.${DOMAIN}" \
  --non-interactive \
  --agree-tos \
  --email "${EMAIL}" \
  --redirect

echo "==> 测试自动续期"
certbot renew --dry-run

echo "==> HTTPS 配置完成！"
echo "    访问地址：https://${DOMAIN}"
