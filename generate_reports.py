#!/usr/bin/env python3
"""
Script de génération de rapports personnalisés (PDF et Word) à partir des résultats Robot Framework.
Inclut métriques, chartes et résumé des tests.
Usage : python generate_reports.py <output_dir>
Exemple : python generate_reports.py reports
"""

import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from collections import defaultdict
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from docx import Document
from docx.shared import Inches
import io

def parse_robot_output(output_xml):
    """Parse le fichier output.xml de Robot Framework."""
    if not os.path.isfile(output_xml):
        raise FileNotFoundError(f"Fichier output.xml non trouvé : {output_xml}")

    tree = ET.parse(output_xml)
    root = tree.getroot()

    stats = {
        'total': 0,
        'passed': 0,
        'failed': 0,
        'skipped': 0,
        'duration': 0,
        'tests': []
    }

    for suite in root.findall('.//suite'):
        for test in suite.findall('.//test'):
            status = test.find('status')
            if status is not None:
                stats['total'] += 1
                # Le statut est dans l'attribut 'status' du XML, pas dans le texte
                stat = status.get('status', 'UNKNOWN').lower().strip()
                if stat == 'pass':
                    stats['passed'] += 1
                elif stat == 'fail':
                    stats['failed'] += 1
                else:
                    stats['skipped'] += 1

                duration = float(status.get('elapsedtime', 0)) / 1000  # en secondes
                stats['duration'] += duration

                stats['tests'].append({
                    'name': test.get('name', 'Unknown'),
                    'status': stat,
                    'duration': duration,
                    'suite': suite.get('name', 'Unknown')
                })

    return stats

def generate_chart(stats, output_dir):
    """Génère un graphique en camembert des résultats."""
    if stats['total'] == 0:
        print("⚠️ Aucun test détecté. Graphique non généré.")
        return None

    labels = []
    sizes = []
    colors_chart = []

    if stats['passed'] > 0:
        labels.append('Passed')
        sizes.append(stats['passed'])
        colors_chart.append('green')
    if stats['failed'] > 0:
        labels.append('Failed')
        sizes.append(stats['failed'])
        colors_chart.append('red')
    if stats['skipped'] > 0:
        labels.append('Skipped')
        sizes.append(stats['skipped'])
        colors_chart.append('gray')

    if not sizes:
        print("⚠️ Aucun résultat de test. Graphique non généré.")
        return None

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.pie(sizes, labels=labels, colors=colors_chart, autopct='%1.1f%%', startangle=90)
    ax.axis('equal')
    plt.title('Test Results Distribution')

    chart_path = os.path.join(output_dir, 'test_chart.png')
    plt.savefig(chart_path, dpi=100, bbox_inches='tight')
    plt.close()
    return chart_path

def generate_pdf_report(stats, chart_path, output_dir):
    """Génère un rapport PDF."""
    pdf_path = os.path.join(output_dir, 'test_report.pdf')
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Titre
    story.append(Paragraph("Rapport de Tests Automatisés", styles['Title']))
    story.append(Spacer(1, 12))

    # Date
    story.append(Paragraph(f"Généré le : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 12))

    # Métriques
    story.append(Paragraph("Métriques Globales", styles['Heading2']))
    data = [
        ['Total Tests', str(stats['total'])],
        ['Tests Réussis', str(stats['passed'])],
        ['Tests Échoués', str(stats['failed'])],
        ['Tests Ignorés', str(stats['skipped'])],
        ['Durée Totale (s)', f"{stats['duration']:.2f}"],
        ['Taux de Réussite (%)', f"{(stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0:.2f}"]
    ]
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ]))
    story.append(table)
    story.append(Spacer(1, 12))

    # Graphique
    if chart_path:
        story.append(Paragraph("Distribution des Résultats", styles['Heading2']))
        story.append(Image(chart_path, width=400, height=300))
        story.append(Spacer(1, 12))

    # Détails des tests
    story.append(Paragraph("Détails des Tests", styles['Heading2']))
    test_data = [['Suite', 'Test', 'Statut', 'Durée (s)']]
    for test in stats['tests']:
        test_data.append([test['suite'], test['name'], test['status'], f"{test['duration']:.2f}"])
    test_table = Table(test_data)
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ]))
    story.append(test_table)

    doc.build(story)
    return pdf_path

def generate_word_report(stats, chart_path, output_dir):
    """Génère un rapport Word."""
    doc_path = os.path.join(output_dir, 'test_report.docx')
    doc = Document()

    # Titre
    doc.add_heading('Rapport de Tests Automatisés', 0)

    # Date
    doc.add_paragraph(f"Généré le : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Métriques
    doc.add_heading('Métriques Globales', level=2)
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Métrique'
    hdr_cells[1].text = 'Valeur'

    metrics = [
        ('Total Tests', str(stats['total'])),
        ('Tests Réussis', str(stats['passed'])),
        ('Tests Échoués', str(stats['failed'])),
        ('Tests Ignorés', str(stats['skipped'])),
        ('Durée Totale (s)', f"{stats['duration']:.2f}"),
        ('Taux de Réussite (%)', f"{(stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0:.2f}")
    ]
    for metric, value in metrics:
        row_cells = table.add_row().cells
        row_cells[0].text = metric
        row_cells[1].text = value

    # Graphique
    if chart_path:
        doc.add_heading('Distribution des Résultats', level=2)
        doc.add_picture(chart_path, width=Inches(5))

    # Détails des tests
    doc.add_heading('Détails des Tests', level=2)
    test_table = doc.add_table(rows=1, cols=4)
    test_table.style = 'Table Grid'
    hdr_cells = test_table.rows[0].cells
    hdr_cells[0].text = 'Suite'
    hdr_cells[1].text = 'Test'
    hdr_cells[2].text = 'Statut'
    hdr_cells[3].text = 'Durée (s)'

    for test in stats['tests']:
        row_cells = test_table.add_row().cells
        row_cells[0].text = test['suite']
        row_cells[1].text = test['name']
        row_cells[2].text = test['status']
        row_cells[3].text = f"{test['duration']:.2f}"

    doc.save(doc_path)
    return doc_path

def main():
    if len(sys.argv) != 2:
        print("Usage : python generate_reports.py <output_dir>")
        print("Exemple : python generate_reports.py reports")
        sys.exit(1)

    output_dir = sys.argv[1]
    output_xml = os.path.join(output_dir, 'output.xml')

    try:
        stats = parse_robot_output(output_xml)
        chart_path = generate_chart(stats, output_dir)
        pdf_path = generate_pdf_report(stats, chart_path, output_dir)
        word_path = generate_word_report(stats, chart_path, output_dir)

        print("✅ Rapports générés :")
        print(f"   - PDF : {pdf_path}")
        print(f"   - Word : {word_path}")
        print(f"   - Graphique : {chart_path}")

    except Exception as e:
        print(f"❌ Erreur lors de la génération : {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()