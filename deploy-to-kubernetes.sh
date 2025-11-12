#!/bin/bash

echo "🚀 Deploying Security Scanner to Kubernetes..."

# Создаем namespace
kubectl apply -f kubernetes/namespace.yaml

# Применяем секреты и конфиги
kubectl apply -f kubernetes/secrets/
kubectl apply -f kubernetes/configmaps/

# Развертываем базу данных и Redis
kubectl apply -f kubernetes/deployments/db-deployment.yaml
kubectl apply -f kubernetes/deployments/redis-deployment.yaml

# Ждем готовности БД
echo "⏳ Waiting for database to be ready..."
kubectl wait --for=condition=ready pod -l app=security-scanner,component=db -n security-scanner --timeout=120s

# Развертываем основное приложение
kubectl apply -f kubernetes/deployments/backend-deployment.yaml
kubectl apply -f kubernetes/deployments/frontend-deployment.yaml

# Развертываем мониторинг
kubectl apply -f kubernetes/monitoring/

# Развертываем HPA
kubectl apply -f kubernetes/hpa/

# Развертываем Ingress (если нужен)
# kubectl apply -f kubernetes/ingress/

echo "✅ Deployment completed!"
echo ""
echo "📊 Check status:"
echo "kubectl get all -n security-scanner"
echo ""
echo "🌐 Access the application:"
echo "kubectl port-forward -n security-scanner svc/security-scanner-frontend 3000:3000"
echo "Then open: http://localhost:3000"