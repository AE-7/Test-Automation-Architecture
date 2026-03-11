# Documentation du Projet Test Automation Architecture

## Vue d'ensemble

Le projet **Test Automation Architecture** est une architecture modulaire et évolutive pour l'automatisation des tests IHM (Interface Homme-Machine) web et mobile. Il utilise **Robot Framework** comme framework principal, combiné à **SeleniumLibrary** pour les tests web et **AppiumLibrary** pour les tests mobiles. L'architecture suit le pattern **Page Object Model (POM)** pour une meilleure maintenabilité et réutilisabilité du code.

### Technologies utilisées
- **Robot Framework** : Framework de test basé sur des mots-clés (keywords), supportant la syntaxe BDD (Given/When/Then).
- **Selenium** : Pour l'automatisation des navigateurs web (Chrome, Firefox, etc.).
- **Appium** : Pour l'automatisation des applications mobiles (Android/iOS).
- **Python** : Langage sous-jacent pour les bibliothèques personnalisées.
- **Jenkins** : Pour l'intégration continue (CI/CD) avec pipeline automatisé.
- **Allure** : Pour la génération de rapports visuels (optionnel).
- **Matplotlib, ReportLab, python-docx** : Pour la génération de rapports PDF/Word personnalisés.

### Structure de l'architecture
L'architecture est organisée en dossiers pour séparer les responsabilités :
- `tests/suites/` : Suites de tests organisées par domaine (web, mobile, etc.).
- `resources/pages/` : Implémentation du POM (une ressource par page/écran).
- `resources/common/` : Ressources partagées (variables, setup/teardown).
- `libraries/` : Bibliothèques Python personnalisées pour extensions.
- `config/` : Configurations (ex. : robot.yaml pour options globales).
- `reports/` : Rapports générés automatiquement lors des exécutions.
- `features/` : Scénarios BDD générés à partir d'XML Jira (optionnel).
- À la racine : scripts utilitaires (`generate_reports.py`, `generate_tests_from_jira_xml.py`, `run_tests_and_reports.bat`).

Cette structure favorise la modularité : les tests utilisent des keywords des POM, évitant la duplication et facilitant les mises à jour (ex. : changement d'UI).

### Prérequis
- Python 3.8+ installé.
- Dépendances : `pip install -r requirements.txt` (incluant SeleniumLibrary, AppiumLibrary, Allure, et utilitaires de reporting/PDF/Word).
- Pour mobile : Appium Server installé (`npm install -g appium`), avec drivers (ex. : UiAutomator2 pour Android).
- Pour CI : Jenkins avec plugins Robot Framework et Allure.

### Installation et vérification
1. Clonez le projet depuis Git.
2. Lancez `python verify_setup.py` pour vérifier que tout est installé et présent.
3. Exécutez un test exemple : `robot --outputdir reports tests/suites/web_tests.robot`.
4. (Optionnel) pour exécuter un cycle complet avec génération de rapport, lancez `run_tests_and_reports.bat`.

## Comment ajouter un keyword

Un keyword est une action réutilisable dans Robot Framework, souvent implémentée dans les ressources POM pour encapsuler des interactions avec l'UI.

### Étapes pour ajouter un keyword
1. **Choisissez la ressource POM appropriée** : Par exemple, pour une action sur la page de login, éditez `resources/pages/LoginPage.robot`.
2. **Ajoutez la section Keywords** : Si elle n'existe pas, créez-la avec `*** Keywords ***`.
3. **Définissez le keyword** : Utilisez des mots-clés de bibliothèque (ex. : SeleniumLibrary) et des arguments si nécessaire.
4. **Documentez** : Ajoutez `[Documentation]` pour décrire le keyword.
5. **Testez** : Appelez le keyword dans un test et exécutez pour valider.

### Exemple : Ajouter un keyword pour saisir un email
Éditez `resources/pages/LoginPage.robot` :

```
*** Settings ***
Library    SeleniumLibrary

*** Variables ***
${EMAIL_FIELD}    id=email

*** Keywords ***
Enter Email
    [Arguments]    ${email}
    [Documentation]    Saisit l'adresse email dans le champ dédié
    Input Text    ${EMAIL_FIELD}    ${email}
```

- **Utilisation dans un test** : `Enter Email    user@example.com`
- **Bonnes pratiques** :
  - Utilisez des locators robustes (id, data-cy, xpath fiable).
  - Ajoutez des waits (ex. : `Wait Until Element Is Visible`).
  - Nommez les keywords de manière descriptive (verbe + objet).
  - Si le keyword est complexe, divisez-le en sous-keywords.

## Comment ajouter un cas de test

Un cas de test est un scénario spécifique dans une suite, utilisant des keywords pour valider une fonctionnalité.

### Étapes pour ajouter un cas de test
1. **Choisissez la suite appropriée** : Par exemple, pour un test web, éditez `tests/suites/web_tests.robot`.
2. **Ajoutez la section Test Cases** : Si elle n'existe pas, créez-la avec `*** Test Cases ***`.
3. **Définissez le test** : Donnez un nom descriptif, ajoutez `[Documentation]` et `[Tags]`.
4. **Écrivez les steps** : Utilisez des keywords des ressources (POM, common).
5. **Testez** : Exécutez la suite pour valider.

### Exemple : Ajouter un test de login invalide
Éditez `tests/suites/web_tests.robot` :

```
*** Settings ***
Resource    ../../resources/common/BaseTest.robot
Resource    ../../resources/pages/LoginPage.robot
Resource    ../../resources/common/Variables.robot

*** Test Cases ***
Login With Invalid Credentials
    [Documentation]    Test de login avec credentials invalides
    [Tags]    web    negative
    Open Browser To Login Page
    Login With Credentials    invaliduser    invalidpass
    Verify Login Failed
    Close Browser
```

- **Utilisation** : Lancez `robot --outputdir reports tests/suites/web_tests.robot`.
- **Bonnes pratiques** :
  - Un test = une fonctionnalité (pas trop long).
  - Utilisez des tags pour filtrer (ex. : `--include negative`).
  - Ajoutez des assertions (ex. : `Element Should Be Visible`).
  - Si BDD, structurez en Given/When/Then.

## Comment ajouter une suite de tests

Une suite de tests est un fichier `.robot` regroupant plusieurs cas de test pour un domaine spécifique.

### Étapes pour ajouter une suite de tests
1. **Créez un nouveau fichier** : Dans `tests/suites/`, créez un fichier `.robot` (ex. : `api_tests.robot`).
2. **Ajoutez les sections** : Settings, Test Cases, Keywords (si nécessaire).
3. **Importez les ressources** : Utilisez `Resource` pour les POM et common.
4. **Écrivez les tests** : Comme décrit ci-dessus.
5. **Intégrez au pipeline** : Ajoutez dans le Jenkinsfile si nécessaire.

### Exemple : Créer une suite pour tests API
Créez `tests/suites/api_tests.robot` :

```
*** Settings ***
Library    RequestsLibrary
Resource    ../../resources/common/Variables.robot

*** Test Cases ***
Get User Data
    [Documentation]    Test API pour récupérer les données utilisateur
    [Tags]    api    smoke
    Create Session    api    ${BASE_URL}
    ${response}=    Get Request    api    /users/1
    Should Be Equal As Strings    ${response.status_code}    200
    Should Contain    ${response.text}    "name"
```

- **Utilisation** : Lancez `robot --outputdir reports tests/suites/api_tests.robot`.
- **Bonnes pratiques** :
  - Organisez par domaine (web, mobile, api).
  - Réutilisez les ressources communes.
  - Pour CI, ajoutez des stages dans Jenkinsfile (ex. : `stage('Run API Tests')`).
  - Si volumineuse, divisez en sous-suites.

## Rapports personnalisés

La génération de rapports va au‑delà du rapport HTML natif. Un script Python (`generate_reports.py`) parcourt
le `output.xml` généré par Robot Framework et produit un PDF / Word contenant :

- Nombre total de tests, taux de réussite, durée.
- Graphiques (matplotlib) et tableaux formatés (ReportLab).
- Export Word pour envoi par mail.

Le script est appelé automatiquement par le keyword `Generate Reports` situé
dans `resources/common/BaseTest.robot`; il peut aussi être lancé manuellement :

```bat
python generate_reports.py reports
```

Sur Windows un wrapper est disponible :

```bat
run_tests_and_reports.bat
```

qui exécute les tests web et lance la génération de rapport ensuite.

Dans Jenkins, une étape dédiée (`Generate Reports`) est prévue (voir Jenkinsfile).
Le rôle principal de ce script est d'enrichir le dossier `reports/` avec des
documents lisibles par les métiers.

## Bonnes pratiques générales
- **Locators** : Privilégiez `id`, `data-cy`, `name` ; évitez les xpath fragiles.
- **Maintenance** : Mettez à jour les POM lors de changements UI.
- **Rapports** : Utilisez Allure pour des rapports détaillés.
- **Versionning** : Commitez les changements avec des messages clairs.
- **Sécurité** : Stockez les credentials dans Jenkins, pas en dur.
- **Évolutivité** : Ajoutez des bibliothèques custom pour des besoins spécifiques.

## Support et évolution
- Pour générer des tests depuis un export XML Jira : `python generate_tests_from_jira_xml.py <xml_file>` (produit des `.feature` et des `.robot`).
- Pour exécuter un cycle local complet avec rapports : `run_tests_and_reports.bat` ou lancez `python generate_reports.py reports` après un run Robot.
- Pour CI : Le Jenkinsfile automatise checkout, installation, exécution des tests web/mobile et la génération de rapports, puis archive les artefacts.
- Contact : En cas de questions, consultez le README.md ou les logs Jenkins.

Cette architecture est conçue pour scaler avec votre projet. Commencez petit, ajoutez progressivement des keywords et tests selon vos besoins.