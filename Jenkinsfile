pipeline {
    agent any
    parameters {
        string(name: 'FILTRE_TEST', defaultValue: 'rsva_ft_01', description: 'Test a automatiser (-k pytest). Vide = les 24 tests.')
    }
    options { timestamps(); timeout(time: 30, unit: 'MINUTES') }
    environment {
        WEBTOURS_URL = 'http://127.0.0.1:1080'
        PYTHONUTF8   = '1'
    }
    stages {
        stage('Dépendances') {
            steps { bat 'python -m pip install -r requirements.txt' }
        }
        stage('Démarrer WebTours') {
            steps { bat 'scripts\\start_webtours.bat' }
        }
        stage('Tests automatises') {
            steps {
                // Les tests qui détectent un bug échouent : build UNSTABLE, pas FAILED.
                catchError(buildResult: 'UNSTABLE', stageResult: 'UNSTABLE') {
                    bat "python -m pytest -k \"${params.FILTRE_TEST}\""
                }
            }
        }
    }
    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
            script {
                // Envoi des résultats vers Xray si les secrets sont configurés
                if (env.XRAY_CLIENT_ID) {
                    bat 'python scripts\\envoyer_resultats_xray.py'
                }
            }
        }
    }
}
