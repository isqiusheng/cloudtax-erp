pipeline {
    agent any

    options {
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(name: 'RUN_API_TESTS', defaultValue: true, description: '部署成功后自动触发下游接口自动化测试')
        choice(name: 'TEST_MARKER', choices: ['smoke or regression', 'smoke', 'regression'], description: '下游测试执行范围')
    }

    environment {
        API_USER_PHONE = credentials('user-center-phone')
        API_USER_PWD   = credentials('user-center-password')
        APP_IMAGE      = "cloudtax-erp:${BUILD_NUMBER}"
        APP_CONTAINER  = 'cloudtax-erp-test'
        SHARED_NET     = 'erp-test-net'
    }

    stages {
        stage('构建网站镜像') {
            steps {
                sh 'docker build -t "${APP_IMAGE}" -t cloudtax-erp:latest .'
            }
        }

        stage('部署测试环境') {
            steps {
                sh '''
                  docker network inspect "${SHARED_NET}" >/dev/null 2>&1 || docker network create "${SHARED_NET}"
                  docker rm -f preview-shop "${APP_CONTAINER}" 2>/dev/null || true

                  docker run -d \
                    --name "${APP_CONTAINER}" \
                    --network "${SHARED_NET}" \
                    --restart unless-stopped \
                    -p 5001:5000 \
                    -e API_USER_PHONE \
                    -e API_USER_PWD \
                    "${APP_IMAGE}"
                '''
            }
        }

        stage('健康检查') {
            steps {
                sh '''
                  READY=0
                  for i in $(seq 1 15); do
                    if docker exec "${APP_CONTAINER}" python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2)" >/dev/null 2>&1; then
                      READY=1
                      break
                    fi
                    sleep 1
                  done
                  if [ "${READY}" -ne 1 ]; then
                    echo "CloudTax ERP 启动超时！"
                    docker logs "${APP_CONTAINER}" || true
                    exit 1
                  fi
                  echo "CloudTax ERP 健康检查通过：http://127.0.0.1:5001"
                '''
            }
        }

        stage('触发下游接口自动化') {
            when {
                expression { params.RUN_API_TESTS != false }
            }
            steps {
                build job: 'cloudtax-erp-api-tests',
                      parameters: [
                          string(name: 'BASE_URL', value: 'http://cloudtax-erp-test:5000'),
                          string(name: 'MARKER', value: (params.TEST_MARKER ?: 'smoke or regression'))
                      ],
                      wait: true,
                      propagate: true
            }
        }
    }

    post {
        always {
            sh 'docker rmi -f "${APP_IMAGE}" 2>/dev/null || true'
        }
        success {
            echo '部署及下游自动化验证全部通过！质量门禁放行！'
        }
        failure {
            echo '部署失败或下游接口测试未通过，已阻断发布！'
        }
    }
}
