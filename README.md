# Test Automation Architecture

## Description
Automatisation IHM web (Selenium) et mobile (Appium) avec Robot Framework et POM.

## Installation
pip install -r requirements.txt

## Exécution
- Web : robot --outputdir reports tests/suites/web_tests.robot
- Mobile : Lance Appium (`appium --address 127.0.0.1:4723`), puis `robot --outputdir reports tests/suites/mobile_tests.robot`
- Tous : robot --outputdir reports tests/
- Avec tags : robot --include smoke --outputdir reports tests/

## Architecture
- POM dans resources/pages/
- Tests dans tests/suites/
- Ressources communes dans resources/common/