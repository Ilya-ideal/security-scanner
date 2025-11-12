#!/bin/bash

echo "🧹 Cleaning up Security Scanner from Kubernetes..."

kubectl delete -f kubernetes/ingress/ --ignore-not-found=true
kubectl delete -f kubernetes/hpa/ --ignore-not-found=true
kubectl delete -f kubernetes/monitoring/ --ignore-not-found=true
kubectl delete -f kubernetes/deployments/ --ignore-not-found=true
kubectl delete -f kubernetes/configmaps/ --ignore-not-found=true
kubectl delete -f kubernetes/secrets/ --ignore-not-found=true
kubectl delete namespace security-scanner --ignore-not-found=true

echo "✅ Cleanup completed!"