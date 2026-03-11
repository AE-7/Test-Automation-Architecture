#!/usr/bin/env python3
"""
Script de génération automatique de tests Robot Framework à partir d'un XML Jira.
Génère des fichiers .feature (Gherkin) et .robot (Robot Framework) avec syntaxe Given/When/Then.
Usage : python generate_tests_from_jira_xml.py <fichier_xml>
Exemple : python generate_tests_from_jira_xml.py stories.xml
"""

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

def clean_text(text):
    """Nettoie le texte : supprime les sauts de ligne, espaces multiples."""
    if not text:
        return ""
    return text.replace('\n', ' ').replace('\r', ' ').strip()

def parse_jira_xml(xml_file):
    """Parse le XML Jira et extrait les tests."""
    tree = ET.parse(xml_file)
    root = tree.getroot()

    tests = []
    for item in root.findall("./channel/item"):
        issue_key = clean_text(item.findtext("key", "UNKNOWN_KEY"))
        summary = clean_text(item.findtext("summary", "No Summary"))

        # Extraction des steps manuels (customfield id=customfield_11213)
        steps = []
        for cf in item.findall("./customfields/customfield"):
            if cf.attrib.get("id") == "customfield_11213":
                steps_xml = cf.find("./customfieldvalues/steps")
                if steps_xml is not None:
                    for step in steps_xml.findall("step"):
                        action = clean_text(step.findtext("Action"))
                        expected = clean_text(step.findtext("Expected_Result"))
                        if action:
                            steps.append((action, expected))

        # Extraction des datasets (customfield avec "Dataset Values")
        datasets = []
        for cf in item.findall("./customfields/customfield"):
            if cf.attrib.get("customfieldname", "").lower().startswith("dataset values"):
                for row in cf.findall(".//row"):
                    dataset = {}
                    for param in row.findall("parameter"):
                        name = clean_text(param.findtext("name"))
                        value = clean_text(param.findtext("value"))
                        dataset[name] = value
                    if dataset:
                        datasets.append(dataset)

        if steps:
            tests.append({
                'issue_key': issue_key,
                'summary': summary,
                'steps': steps,
                'datasets': datasets
            })

    return tests

def generate_feature_file(test, output_dir):
    """Génère un fichier .feature Gherkin."""
    issue_key = test['issue_key']
    summary = test['summary']
    steps = test['steps']
    datasets = test['datasets']

    # Conversion des steps en Given/When/Then
    gherkin_steps = []
    for i, (action, expected) in enumerate(steps):
        if i == 0:
            keyword = "Given"
        elif i == 1:
            keyword = "When"
        else:
            keyword = "Then"
        gherkin_steps.append(f"    {keyword} {action}")
        if expected and keyword == "Then":
            gherkin_steps.append(f"    # Expected: {expected}")

    # Gestion des datasets (Scenario Outline)
    if datasets:
        param_names = list(datasets[0].keys())
        examples = "    Examples:\n      | " + " | ".join(param_names) + " |\n"
        for ds in datasets:
            examples += "      | " + " | ".join(ds.get(p, "") for p in param_names) + " |\n"
        scenario_type = "Scenario Outline"
    else:
        examples = ""
        scenario_type = "Scenario"

    content = f"""Feature: {summary}

  {scenario_type}: {summary}
{chr(10).join(gherkin_steps)}
{examples}
"""

    filename = f"{issue_key.replace(' ', '_').lower()}.feature"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Feature généré : {filepath}")

def generate_robot_file(test, output_dir):
    """Génère un fichier .robot Robot Framework."""
    issue_key = test['issue_key']
    summary = test['summary']
    steps = test['steps']
    datasets = test['datasets']

    # Header Robot
    content = f"""*** Settings ***
Resource    ../../../resources/common/BaseTest.robot
Resource    ../../../resources/common/Variables.robot
# Ajoute ici les ressources POM nécessaires (ex. : ../../../resources/pages/LoginPage.robot)

*** Test Cases ***
{issue_key}: {summary}
    [Documentation]    Test généré automatiquement depuis Jira
    [Tags]    jira    auto-generated
"""

    # Steps en keywords Robot
    for i, (action, expected) in enumerate(steps):
        if i == 0:
            keyword = "Given"
        elif i == 1:
            keyword = "When"
        else:
            keyword = "Then"
        content += f"    {keyword} {action}\n"
        if expected and keyword == "Then":
            content += f"    # Expected: {expected}\n"

    # Gestion des datasets (Template)
    if datasets:
        param_names = list(datasets[0].keys())
        content += f"    [Template]    {issue_key} Template\n"
        content += "    Examples:\n"
        for ds in datasets:
            content += "    | " + " | ".join(ds.get(p, "") for p in param_names) + " |\n"

    # Template si datasets
    if datasets:
        content += f"\n*** Keywords ***\n{issue_key} Template\n"
        content += f"    [Arguments]    {'    '.join(param_names)}\n"
        for i, (action, expected) in enumerate(steps):
            if i == 0:
                keyword = "Given"
            elif i == 1:
                keyword = "When"
            else:
                keyword = "Then"
            content += f"    {keyword} {action}\n"
            if expected and keyword == "Then":
                content += f"    # Expected: {expected}\n"

    filename = f"{issue_key.replace(' ', '_').lower()}.robot"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Robot test généré : {filepath}")

def main():
    if len(sys.argv) != 2:
        print("Usage : python generate_tests_from_jira_xml.py <fichier_xml>")
        print("Exemple : python generate_tests_from_jira_xml.py stories.xml")
        sys.exit(1)

    xml_file = sys.argv[1]
    if not os.path.isfile(xml_file):
        print(f"❌ Fichier XML non trouvé : {xml_file}")
        sys.exit(1)

    # Création des dossiers de sortie
    features_dir = "features/generated"
    tests_dir = "tests/suites/generated"
    os.makedirs(features_dir, exist_ok=True)
    os.makedirs(tests_dir, exist_ok=True)

    # Parsing et génération
    tests = parse_jira_xml(xml_file)
    if not tests:
        print("❌ Aucun test trouvé dans le XML.")
        sys.exit(1)

    print(f"🔍 {len(tests)} tests trouvés dans {xml_file}")
    for test in tests:
        generate_feature_file(test, features_dir)
        generate_robot_file(test, tests_dir)

    print("✅ Génération terminée !")
    print("📁 Fichiers générés dans :")
    print(f"   - {features_dir}/ (fichiers .feature)")
    print(f"   - {tests_dir}/ (fichiers .robot)")
    print("💡 Prochaines étapes :")
    print("   1. Implémente les keywords dans les POM (resources/pages/)")
    print("   2. Adapte les locators aux éléments de ton app")
    print("   3. Lance les tests : robot --outputdir reports tests/suites/generated/")

if __name__ == "__main__":
    main()