@echo off
REM Script d'automatisation : exécution des tests + génération de rapports

setlocal enabledelayedexpansion

echo 🚀 Exécution des tests Robot Framework...
robot --outputdir reports tests/suites/web_tests.robot

if %errorlevel% neq 0 (
    echo ⚠️ Certains tests web ont échoué, mais on continue...
)

echo.
echo 📊 Génération des rapports personnalisés...
python generate_reports.py reports

if %errorlevel% equ 0 (
    echo ✅ Tests et rapports terminés !
    echo 📁 Fichiers dans : reports\
) else (
    echo ❌ Erreur lors de la génération des rapports
    exit /b 1
)

pause