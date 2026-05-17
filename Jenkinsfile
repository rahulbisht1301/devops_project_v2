pipeline {
    agent any

    // A parameter keeps the DockerHub username configurable without hardcoding secrets.
    parameters {
        string(name: 'DOCKERHUB_USERNAME', defaultValue: 'yourdockerhubusername', description: 'DockerHub username used for the image name')
    }

    stages {
        stage('Clone Repository') {
            steps {
                script {
                    // Build the image name once so later stages can reuse it.
                    env.DOCKERHUB_IMAGE = "${params.DOCKERHUB_USERNAME}/house-price-api:latest"
                }
                // Jenkins checks out the exact code that triggered the webhook.
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                // Build the production image that will later be pushed to DockerHub.
                sh 'docker build -t ${DOCKERHUB_IMAGE} .'
            }
        }

        stage('Login to DockerHub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DOCKERHUB_USER', passwordVariable: 'DOCKERHUB_PASS')]) {
                    // Use Jenkins credentials so the DockerHub password is never hardcoded.
                    sh 'echo "$DOCKERHUB_PASS" | docker login -u "$DOCKERHUB_USER" --password-stdin'
                }
            }
        }

        stage('Push Image to DockerHub') {
            steps {
                // Push the newly built image so Kubernetes can pull the latest version.
                sh 'docker push ${DOCKERHUB_IMAGE}'
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                // Apply the Kubernetes manifests and then restart the deployment to pick up the new image.
                sh 'kubectl apply -f deployment.yaml'
                sh 'kubectl apply -f service.yaml'
                sh 'kubectl rollout restart deployment house-price-api'
            }
        }
    }
}
