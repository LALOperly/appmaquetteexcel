from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.units import inch
from io import BytesIO

class PDFReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.width, self.height = A4

    def generate_report(self, filename, date_str, stats, chart_buffer, discrepancies):
        """
        Génère un rapport PDF.
        
        :param filename: Chemin du fichier de sortie.
        :param date_str: Date du rapport.
        :param stats: Dictionnaire contenant 'matched', 'unmatched', 'suggestions', 'total'.
        :param chart_buffer: BytesIO contenant l'image des graphiques.
        :param discrepancies: Liste de dictionnaires représentant les anomalies (NON TROUVE/SUGGESTION).
        """
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []

        # Titre
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center
        )
        story.append(Paragraph("Rapport de Correspondance", title_style))
        story.append(Spacer(1, 12))

        # Date
        date_style = ParagraphStyle(
            'DateStyle',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.gray
        )
        story.append(Paragraph(f"Date du rapport : {date_str}", date_style))
        story.append(Spacer(1, 20))

        # Statistiques
        story.append(Paragraph("Statistiques Globales", self.styles['Heading2']))
        
        stat_data = [
            ["Métrique", "Valeur"],
            ["Total Étudiants Traités", str(stats.get('total', 0))],
            ["Correspondances Exactes (Trouvés)", str(stats.get('matched', 0))],
            ["Suggestions (Correspondance Floue)", str(stats.get('suggestions', 0))],
            ["Non Trouvés", str(stats.get('unmatched', 0))]
        ]
        
        t = Table(stat_data, colWidths=[4*inch, 2*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(t)
        story.append(Spacer(1, 20))

        # Graphiques
        if chart_buffer:
            story.append(Paragraph("Aperçu Visuel", self.styles['Heading2']))
            try:
                # Sauvegarder la position du buffer
                chart_buffer.seek(0)
                img = Image(chart_buffer)
                # Ajuster la taille de l'image pour qu'elle tienne sur la page
                img_width = 6 * inch
                aspect = img.imageHeight / float(img.imageWidth)
                img.drawHeight = img_width * aspect
                img.drawWidth = img_width
                story.append(img)
                story.append(Spacer(1, 20))
            except Exception as e:
                 story.append(Paragraph(f"Erreur d'affichage du graphique: {e}", self.styles['Normal']))

        # Liste des anomalies (Discrepancies)
        story.append(Paragraph("Top Anomalies / Écarts", self.styles['Heading2']))
        story.append(Paragraph("Liste des éléments 'NON TROUVE' ou 'SUGGESTION' (Top 20)", self.styles['Normal']))
        story.append(Spacer(1, 10))

        if discrepancies:
            disc_data = [["Code", "Nom Excel", "Prénom Excel", "Statut"]]
            for d in discrepancies:
                disc_data.append([
                    str(d.get('CODE', '')),
                    str(d.get('NOM_EXCEL', '')),
                    str(d.get('PRENOM_EXCEL', '')),
                    str(d.get('STATUT', ''))
                ])
            
            # Table des anomalies
            t_disc = Table(disc_data, colWidths=[1.5*inch, 2*inch, 2*inch, 1.5*inch])
            t_disc.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                # Colorier les lignes selon le statut si possible (complexe ici sans logique de row index dynamique simple)
            ]))
            story.append(t_disc)
        else:
            story.append(Paragraph("Aucune anomalie majeure détectée.", self.styles['Normal']))

        doc.build(story)