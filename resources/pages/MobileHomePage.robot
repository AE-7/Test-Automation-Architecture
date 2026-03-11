*** Settings ***
Library    AppiumLibrary

*** Variables ***
${APP_PACKAGE}    com.example.app
${APP_ACTIVITY}    .MainActivity
${HOME_TEXT}    id=home_welcome_text

*** Keywords ***
Open Mobile App
    Open Application    http://127.0.0.1:4723/wd/hub
    ...    platformName=Android
    ...    deviceName=emulator-5554
    ...    appPackage=${APP_PACKAGE}
    ...    appActivity=${APP_ACTIVITY}

Verify Mobile Home Screen
    Wait Until Element Is Visible    ${HOME_TEXT}    timeout=10s
    Element Text Should Be    ${HOME_TEXT}    Welcome to the App

Close Mobile App
    Close Application