# Jenkins et GitHub

- **GitHub** : https://github.com/mahdimssedi051-cell/webtours-qa-rsv (dépôt public, branche master)
- **Pipeline Jenkins** : fichier `Jenkinsfile` à la racine du projet
- **Job Jenkins** : `WebTours-RSV`, configuration exportée dans `WebTours-RSV-config.xml`
  (à copier dans `<JENKINS_HOME>/jobs/WebTours-RSV/config.xml`, ou créer un job « Pipeline from SCM » avec l'URL GitHub ci-dessus)
- **Serveur Jenkins** (non inclus dans le zip) : `D:\web tours\jenkins\jenkins.war`, lancé sur http://localhost:8080
  (commande de démarrage dans `docs/RAPPORT.md`, section 1)
