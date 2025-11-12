# Security Scanner

Modern security scanning solution for applications and files with comprehensive monitoring and beautiful UI.

## Features

- 🔍 **Automatic Security Scanning** - Scans project files for vulnerabilities
- 📊 **Threat Level Classification** - Critical, High, Medium, Low, Info
- 📈 **Real-time Monitoring** - Prometheus + Grafana dashboards
- 🐳 **Containerized** - Docker and Kubernetes ready
- 🔄 **Auto-healing** - Self-recovering containers
- 🎨 **Modern UI** - Beautiful and intuitive React interface
- 📱 **Interactive File Upload** - Drag & drop file scanning
- 📊 **Scan History** - Complete audit trail

## Quick Start

```bash
# Clone repository
git clone https://github.com/your-username/security-scanner.git
cd security-scanner

# Start with Docker Compose
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# Grafana: http://localhost:3001 (admin/admin)
# Prometheus: http://localhost:9090

Kubernetes Deployment
# Start Minikube
minikube start

# Deploy to Kubernetes
kubectl apply -f kubernetes/

# Get frontend URL
minikube service frontend-service --url

Project Structure
security-scanner/
├── backend/          # FastAPI backend
├── frontend/         # React frontend
├── monitoring/       # Prometheus & Grafana
├── kubernetes/       # K8s manifests
└── database/         # Database schemas

API Documentation
Once running, visit http://localhost:8000/docs for interactive API documentation.

Contributing
Fork the repository

Create feature branch (git checkout -b feature/amazing-feature)

Commit changes (git commit -m 'Add amazing feature')

Push to branch (git push origin feature/amazing-feature)

Open Pull Request

License
MIT License - see LICENSE file for details
Этот проект предоставляет:

1. **Полнофункциональный сканер безопасности** с автоматическим обнаружением уязвимостей
2. **Красивый современный интерфейс** на React с TailwindCSS
3. **Комплексный мониторинг** через Prometheus и Grafana
4. **Отказоустойчивость** через Kubernetes и health checks
5. **CI/CD пайплайн** для автоматического развертывания
6. **Интерактивную загрузку файлов** с drag & drop
7. **Детальную историю сканирований** с метриками производительности

Проект готов к использованию и может быть легко расширен дополнительными функциями!