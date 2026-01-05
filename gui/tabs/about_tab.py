import tkinter as tk
from tkinter import ttk

class AboutTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Configure l'onglet À propos"""
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="Excel Matcher & Comparator", 
                               font=("Arial", 20, "bold"))
        title_label.pack(pady=20)
        
        # desc
        desc_text = """
        Application de correspondance et comparaison de fichiers Excel
        
        Fonctionnalités:
        1. Correspondance Excel ↔ Base de Données
           - Recherche d'étudiants dans la base de données
           - Génération de rapports avec correspondances
           
        2. Comparaison Excel ↔ Excel
           - Comparaison de deux fichiers Excel
           - Détection des différences
           - Génération de rapports détaillés
        
        
        Développé pour les besoins
        """
        
        desc_label = ttk.Label(main_frame, text=desc_text, justify=tk.LEFT)
        desc_label.pack(pady=20)
        
        # Instructions
        instructions_frame = ttk.LabelFrame(main_frame, text="Instructions", padding="10")
        instructions_frame.pack(fill=tk.X, pady=10)
        
        instructions = """
        • Pour la correspondance DB: Préparez un fichier Excel avec les colonnes Code, Nom, Prenom
        • Pour la comparaison: Assurez-vous que les fichiers ont une colonne commune (Code, Numéro, etc.)
        • Sauvegardez toujours vos fichiers originaux avant traitement
        """
        
        ttk.Label(instructions_frame, text=instructions, justify=tk.LEFT).pack()
        
        copyright_label = ttk.Label(main_frame, text="© 2024 - Tous droits réservés", 
                                   font=("Arial", 9))
        copyright_label.pack(pady=20)
