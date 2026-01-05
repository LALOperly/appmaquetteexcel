
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from utils import logger

class AnalyticsDashboard(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.figure = None
        self.canvas = None
        self.setup_ui()

    def setup_ui(self):
        """Initialise l'interface du tableau de bord"""
        # Titre
        title_label = ttk.Label(self, text="Tableau de Bord Analytique", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)

        # Création de la figure matplotlib
        # figsize=(largeur, hauteur) en pouces
        self.figure = plt.Figure(figsize=(10, 6), dpi=100)
        
        # Subplots: 1 ligne, 2 colonnes
        self.ax1 = self.figure.add_subplot(121) # Pie chart
        self.ax2 = self.figure.add_subplot(122) # Bar chart

        # Canvas Tkinter pour matplotlib
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Initialiser avec des données vides
        self.update_charts(0, 0, 0)

    def update_charts(self, matched, unmatched, suggestions):
        """Met à jour les graphiques avec les nouvelles données"""
        try:
            # 1. Pie Chart (Répartition Globale)
            self.ax1.clear()
            labels = ['Trouvés', 'Non Trouvés', 'Suggestions']
            sizes = [matched, unmatched, suggestions]
            colors = ['#4CAF50', '#F44336', '#FF9800'] # Vert, Rouge, Orange
            explode = [0.1, 0, 0]  # Mettre en valeur "Trouvés"

            # Filtrer les données nulles pour éviter des labels moches
            # On inclut 'explode' dans le zip pour le filtrer aussi
            filtered_data = [(l, s, c, e) for l, s, c, e in zip(labels, sizes, colors, explode) if s > 0]
            
            if filtered_data:
                f_labels, f_sizes, f_colors, f_explode = zip(*filtered_data)
                self.ax1.pie(f_sizes, labels=f_labels, colors=f_colors, explode=f_explode, 
                             autopct='%1.1f%%', shadow=True, startangle=140)
            else:
                self.ax1.text(0.5, 0.5, "Aucune donnée", ha='center', va='center')
            
            self.ax1.set_title("Répartition des Résultats")

            # 2. Bar Chart (Qualité des Données)
            self.ax2.clear()
            categories = ['Total Traité', 'Succès', 'Echecs/Doutes']
            values = [matched + unmatched + suggestions, matched, unmatched + suggestions]
            bar_colors = ['#2196F3', '#4CAF50', '#FF5722']

            self.ax2.bar(categories, values, color=bar_colors)
            self.ax2.set_title("Volume de Traitement")
            self.ax2.set_ylabel("Nombre d'étudiants")
            
            # Ajouter les valeurs sur les barres
            for i, v in enumerate(values):
                self.ax2.text(i, v, str(v), ha='center', va='bottom')

            # Rafraîchir le canvas
            self.canvas.draw()
            logger.info("Graphiques mis à jour avec succès")
            
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour des graphiques: {e}")

    def get_chart_image(self):
        """Retourne l'image du graphique sous forme de BytesIO"""
        from io import BytesIO
        buf = BytesIO()
        try:
            self.figure.savefig(buf, format='png', dpi=100)
            buf.seek(0)
            return buf
        except Exception as e:
            logger.error(f"Erreur lors de la génération de l'image du graphique: {e}")
            return None
