*** Settings ***
Library    SeleniumLibrary
Library    AppiumLibrary
Library    Process

*** Keywords ***
Setup Web Test
    [Documentation]    Setup pour tests web
    Open Browser    about:blank    chrome
    Maximize Browser Window

Teardown Web Test
    Close All Browsers

Setup Mobile Test
    [Documentation]    Setup pour tests mobile
    # Appium gère l'ouverture dans les pages POM
    No Operation

Teardown Mobile Test
    # if AppiumLibrary available: Close Application
    No Operation

Generate Reports
    [Documentation]    Lance le script Python de génération de rapports après la suite
    Run Process    python    ${CURDIR}${/}..${/}..${/}generate_reports.py    reports
    # attendre la fin si nécessaire
