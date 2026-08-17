#!/bin/bash
# 04-check-dns.sh
# 在本机执行：检查域名 DNS 是否已解析到目标 IP
# 使用方式：bash scripts/04-check-dns.sh

DOMAIN="astory.top"
EXPECTED_IP="8.138.131.62"

echo "==> 检查 ${DOMAIN} 的 DNS 解析..."
RESOLVED=$(dig +short "${DOMAIN}" A | tail -1)

if [ -z "$RESOLVED" ]; then
  echo "❌ 未查到解析记录，请在域名控制台添加 A 记录："
  echo "   主机记录：@    记录类型：A    记录值：${EXPECTED_IP}"
  echo "   主机记录：www  记录类型：A    记录值：${EXPECTED_IP}"
elif [ "$RESOLVED" = "$EXPECTED_IP" ]; then
  echo "✅ DNS 解析正常：${DOMAIN} → ${RESOLVED}"
else
  echo "⚠️  当前解析到：${RESOLVED}，期望：${EXPECTED_IP}"
  echo "   请检查域名控制台的 A 记录是否正确"
fi
