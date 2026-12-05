pipeline {
    agent any

    parameters {
        string(name: 'MODEL_PATH', defaultValue: '/models/best_model.keras',
               description: 'Path (as seen by the Jenkins agent) to the trained best_model.keras file')
        string(name: 'HOST_PORT', defaultValue: '8501',
               description: 'Port the website is published on')
    }

    environment {
        IMAGE_NAME     = 'plant-disease'
        CONTAINER_NAME = 'plant-disease-app'
        TEST_CONTAINER = "plant-disease-test-${BUILD_NUMBER}"
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 60, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest .'
            }
        }

        stage('Smoke test') {
            steps {
                sh '''
                    docker run -d --name ${TEST_CONTAINER} ${IMAGE_NAME}:${BUILD_NUMBER}
                    for i in $(seq 1 30); do
                        if docker exec ${TEST_CONTAINER} python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"; then
                            echo "Application is healthy"
                            exit 0
                        fi
                        sleep 2
                    done
                    echo "Application did not become healthy"
                    docker logs ${TEST_CONTAINER}
                    exit 1
                '''
            }
            post {
                always {
                    sh 'docker rm -f ${TEST_CONTAINER} || true'
                }
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker rm -f ${CONTAINER_NAME} || true

                    docker create \
                        --name ${CONTAINER_NAME} \
                        --restart unless-stopped \
                        -p ${HOST_PORT}:8501 \
                        ${IMAGE_NAME}:${BUILD_NUMBER}

                    if [ -f "${MODEL_PATH}" ]; then
                        docker cp "${MODEL_PATH}" ${CONTAINER_NAME}:/app/models/best_model.keras
                    else
                        echo "WARNING: ${MODEL_PATH} not found - the site will start without a model."
                    fi

                    docker start ${CONTAINER_NAME}
                '''
            }
        }
    }

    post {
        success {
            echo "Deployed ${IMAGE_NAME}:${BUILD_NUMBER} on port ${params.HOST_PORT}"
        }
        always {
            sh 'docker image prune -f || true'
        }
    }
}
