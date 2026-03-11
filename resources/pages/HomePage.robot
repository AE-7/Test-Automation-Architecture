*** Settings ***
Library    SeleniumLibrary

*** Variables ***
${HOME_URL}    https://example.com/home
${WELCOME_TEXT}    xpath=//span[contains(.,'Accès à MAESTRO RESEAU INT G4')]

*** Keywords ***
Navigate To Home Page
    Go To    ${HOME_URL}

Verify Home Page Loaded
    Wait Until Element Is Visible    ${WELCOME_TEXT}    timeout=20s
    Element Text Should Be    ${WELCOME_TEXT}    Accès à MAESTRO RESEAU INT G4