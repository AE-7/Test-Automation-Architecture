*** Settings ***
Resource    ../../resources/common/BaseTest.robot
Resource    ../../resources/pages/MobileHomePage.robot
Resource    ../../resources/common/Variables.robot

*** Test Cases ***
Open Mobile App And Check Home
    [Documentation]    Test d'ouverture d'app mobile et vérification écran d'accueil
    [Tags]    mobile    smoke
    Open Mobile App
    Verify Mobile Home Screen
    Close Mobile App

*** Keywords ***
# Aucun keyword custom ici ; tout est dans les ressources POM