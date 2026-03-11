pipeline {
    agent any  // Utilise n'importe quel agent Jenkins disponible

    environment {
        // Variables d'environnement pour les tests
        ROBOT_OUTPUT_DIR = 'reports'
        ROBOT_OPTIONS = '--outputdir ${ROBOT_OUTPUT_DIR} --loglevel INFO'
        // Variables pour Appium (si mobile)
        APPIUM_PORT = '4723'
        APPIUM_HOST = '127.0.0.1'
    }

    stages {
        stage('Checkout') {
            steps {
                // Récupération du code depuis Git
                checkout scm
            }
        }

        stage('Setup Environment') {
            steps {
                // Installation des dépendances Python
                bat 'python -m pip install --upgrade pip'
                bat 'pip install -r requirements.txt'

                // Vérification du setup (utilise le script verify_setup.py)
                bat 'python verify_setup.py'
            }
        }

        stage('Run Web Tests') {
            steps {
                // Exécution des tests web avec Robot Framework
                bat 'robot ${ROBOT_OPTIONS} tests/suites/web_tests.robot'
            }
            post {
                always {
                    // Archivage des rapports
                    archiveArtifacts artifacts: '${ROBOT_OUTPUT_DIR}/**', allowEmptyArchive: true
                    // Publication des résultats Robot Framework
                    robot outputPath: '${ROBOT_OUTPUT_DIR}/', logFileName: 'log.html', outputFileName: 'output.xml', reportFileName: 'report.html'
                }
            }
        }

        stage('Run Mobile Tests') {
            steps {
                // Démarrage d'Appium en arrière-plan (nécessite Appium installé sur l'agent)
                bat 'start /B appium --address ${APPIUM_HOST} --port ${APPIUM_PORT}'

                // Attendre qu'Appium soit prêt
                bat 'timeout /t 10 /nobreak > nul'

                // Exécution des tests mobile
                bat 'robot ${ROBOT_OPTIONS} tests/suites/mobile_tests.robot'
            }
            post {
                always {
                    // Archivage des rapports
                    archiveArtifacts artifacts: '${ROBOT_OUTPUT_DIR}/**', allowEmptyArchive: true
                    robot outputPath: '${ROBOT_OUTPUT_DIR}/', logFileName: 'log.html', outputFileName: 'output.xml', reportFileName: 'report.html'
                }
            }
        }

        stage('Generate Custom Reports') {
            steps {
                // Génération de rapports PDF et Word personnalisés
                bat 'python generate_reports.py ${ROBOT_OUTPUT_DIR}'
            }
            post {
                always {
                    // Archivage des rapports personnalisés
                    archiveArtifacts artifacts: '${ROBOT_OUTPUT_DIR}/test_report.pdf, ${ROBOT_OUTPUT_DIR}/test_report.docx, ${ROBOT_OUTPUT_DIR}/test_chart.png', allowEmptyArchive: true
                }
            }
        }

        stage('Cleanup') {
            steps {
                // Nettoyage des rapports temporaires si nécessaire
                bat 'if exist ${ROBOT_OUTPUT_DIR} rmdir /s /q ${ROBOT_OUTPUT_DIR}'
            }
        }
    }

    post {
        always {
            // Actions à effectuer toujours (succès ou échec)
            echo 'Pipeline terminé. Vérifiez les rapports ci-dessus.'
        }
        success {
            echo 'Tous les tests sont passés !'
        }
        failure {
            echo 'Certains tests ont échoué. Vérifiez les logs et rapports.'
        }
    }
}