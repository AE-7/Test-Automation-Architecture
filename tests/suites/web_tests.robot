*** Settings ***
Resource    ../../resources/common/BaseTest.robot
Resource    ../../resources/pages/LoginPage.robot
Resource    ../../resources/pages/HomePage.robot
Resource    ../../resources/common/Variables.robot
Suite Teardown    Generate Reports

*** Test Cases ***
Login And Navigate To Home
    [Documentation]    Test de login web et navigation
    [Tags]    web    smoke
    Open Browser To Login Page
    Login With Credentials    FGJF5060    A{~p4g%KCsMA{86wkZ6O
    Verify Home Page Loaded
    Close Browser

Test case number 2
    [Documentation]    Un autre test web
    [Tags]    web
    Open Browser To Login Pagee
    # Actions supplémentaires pour ce test
    Close Browser

*** Keywords ***
# Aucun keyword custom ici ; tout est dans les ressources POM