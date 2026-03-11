#!/usr/bin/env python3
"""
Script de vérification post-clone/pull pour le projet Test Automation Architecture.
Vérifie que tous les requirements Python sont installés et que tous les fichiers critiques sont présents.
Usage : python verify_setup.py
"""

import os
import sys
import subprocess

# Liste des modules Python à vérifier (basés sur requirements.txt)
REQUIRED_MODULES = [
    'robot',
    'robot.libraries.SeleniumLibrary',
    'robot.libraries.AppiumLibrary',
    'robot.libraries.JSONLibrary',
    'allure_robotframework'
]

# Liste des fichiers critiques à vérifier (chemins relatifs à la racine)
REQUIRED_FILES = [
    'requirements.txt',
    'README.md',
    'config/robot.yaml',
    'tests/__init__.robot',
    'tests/suites/web_tests.robot',
    'tests/suites/mobile_tests.robot',
    'resources/__init__.robot',
    'resources/common/BaseTest.robot',
    'resources/common/Variables.robot',
    'resources/pages/LoginPage.robot',
    'resources/pages/HomePage.robot',
    'resources/pages/MobileHomePage.robot',
    'libraries/CustomLibrary.py'
]

def check_python_modules():
    """Vérifie que tous les modules requis sont installés."""
    print("🔍 Vérification des modules Python requis...")
    missing_modules = []
    for module in REQUIRED_MODULES:
        try:
            __import__(module)
            print(f"✅ {module} : installé")
        except ImportError:
            missing_modules.append(module)
            print(f"❌ {module} : manquant")

    if missing_modules:
        print(f"\n⚠️ Modules manquants : {', '.join(missing_modules)}")
        print("Installez-les avec : pip install -r requirements.txt")
        return False
    else:
        print("✅ Tous les modules sont installés.")
        return True

def check_files():
    """Vérifie que tous les fichiers critiques sont présents."""
    print("\n🔍 Vérification des fichiers critiques...")
    missing_files = []
    for file_path in REQUIRED_FILES:
        if os.path.isfile(file_path):
            print(f"✅ {file_path} : présent")
        else:
            missing_files.append(file_path)
            print(f"❌ {file_path} : manquant")

    if missing_files:
        print(f"\n⚠️ Fichiers manquants : {', '.join(missing_files)}")
        print("Vérifiez votre clone Git ou contactez l'équipe.")
        return False
    else:
        print("✅ Tous les fichiers critiques sont présents.")
        return True

def check_robot_framework():
    """Vérifie que Robot Framework peut être exécuté."""
    print("\n🔍 Vérification de Robot Framework...")
    try:
        result = subprocess.run([sys.executable, '-m', 'robot', '--version'],
                                capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Robot Framework : {result.stdout.strip()}")
            return True
        else:
            print("❌ Robot Framework : échec de l'exécution")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ Robot Framework : non installé ou non accessible")
        return False

def main():
    """Fonction principale."""
    print("🚀 Vérification du setup du projet Test Automation Architecture\n")

    # Vérifier le répertoire de travail
    if not os.path.isfile('requirements.txt'):
        print("❌ Erreur : Lancez ce script depuis la racine du projet (où se trouve requirements.txt).")
        sys.exit(1)

    # Exécuter les vérifications
    modules_ok = check_python_modules()
    files_ok = check_files()
    robot_ok = check_robot_framework()

    # Résumé
    print("\n📊 Résumé :")
    if modules_ok and files_ok and robot_ok:
        print("✅ Setup complet ! Vous pouvez lancer les tests.")
        print("Exemples :")
        print("  - Web : robot --outputdir reports tests/suites/web_tests.robot")
        print("  - Mobile : robot --outputdir reports tests/suites/mobile_tests.robot")
    else:
        print("❌ Setup incomplet. Corrigez les erreurs ci-dessus.")
        sys.exit(1)

if __name__ == "__main__":
    main()