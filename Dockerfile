# 商机监控助手 - 静态前端（当前为原型页）
FROM nginx:alpine

# 前端以 index.html 提供，根路径即可访问
COPY 商机监控助手.html /usr/share/nginx/html/index.html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
