pipeline {
    agent any
    
    environment {
        DOCKER_REGISTRY = 'your-registry'
        KUBE_CONFIG = credentials('kubeconfig')
    }
    
    stages {
        stage('Build') {
            steps {
                sh 'docker build -t ${DOCKER_REGISTRY}/security-scanner-backend:${BUILD_NUMBER} ./backend'
                sh 'docker build -t ${DOCKER_REGISTRY}/security-scanner-frontend:${BUILD_NUMBER} ./frontend'
            }
        }
        
        stage('Test') {
            steps {
                sh 'docker run ${DOCKER_REGISTRY}/security-scanner-backend:${BUILD_NUMBER} python -m pytest'
            }
        }
        
        stage('Push') {
            steps {
                sh 'docker push ${DOCKER_REGISTRY}/security-scanner-backend:${BUILD_NUMBER}'
                sh 'docker push ${DOCKER_REGISTRY}/security-scanner-frontend:${BUILD_NUMBER}'
            }
        }
        
        stage('Deploy') {
            steps {
                sh 'kubectl set image deployment/security-scanner-backend backend=${DOCKER_REGISTRY}/security-scanner-backend:${BUILD_NUMBER}'
                sh 'kubectl set image deployment/security-scanner-frontend frontend=${DOCKER_REGISTRY}/security-scanner-frontend:${BUILD_NUMBER}'
                sh 'kubectl rollout status deployment/security-scanner-backend'
                sh 'kubectl rollout status deployment/security-scanner-frontend'
            }
        }
    }
    
    post {
        always {
            cleanWs()
        }
        success {
            slackSend channel: '#deployments', message: "Security Scanner deployed successfully: ${BUILD_URL}"
        }
        failure {
            slackSend channel: '#deployments', message: "Security Scanner deployment failed: ${BUILD_URL}"
        }
    }
}