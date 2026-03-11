*** Settings ***
Library    SeleniumLibrary

*** Variables ***
${LOGIN_URL}    https://mlogin.wam-ba.sso.intraorange/login?TARGET=https://mytools-portal.sso-test.infra.ftgroup/binbeemytools/Home/Portfolio
${USERNAME_FIELD}    id=user
${PASSWORD_FIELD}    id=password
${LOGIN_BUTTON}      //*[@id='spanLinkValidForm']

*** Keywords ***
Open Browser To Login Page
    Open Browser    ${LOGIN_URL}    firefox
    Maximize Browser Window

Login With Credentials
    [Arguments]    ${username}    ${password}
    Input Text    ${USERNAME_FIELD}    ${username}
    Input Text    ${PASSWORD_FIELD}    ${password}
    Click Element    ${LOGIN_BUTTON}

Verify Login Success
    Wait Until Page Contains    Welcome    timeout=10s