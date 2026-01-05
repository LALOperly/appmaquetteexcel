import tkinter as tk
from tkinter import ttk, messagebox
import threading
from utils import logger

try:
    from excel_matcher import ExcelMatcher
    from database_manager import DatabaseManager
    from excel_comparator import ExcelComparator
    from analytics_dashboard import AnalyticsDashboard
    
    # Imports des nouveaux onglets
    from gui.tabs.db_match_tab import DbMatchTab
    from gui.tabs.compare_tab import CompareTab
    from gui.tabs.batch_tab import BatchTab
    from gui.tabs.settings_tab import SettingsTab
    from gui.tabs.about_tab import AboutTab
    
    HAS_MODULES = True
except ImportError as e:
    logger.error(f"Erreur d'importation: {e}")
    HAS_MODULES = False

class ExcelMatcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Correspondance et Comparaison Excel - Base de Données")
        self.root.geometry("1100x850")
        
        self.db = None
        self.matcher = None
        self.comparator = None
        self.dashboard = None
        self.db_connected = False
        
        # Modules init
        if HAS_MODULES:
            try:
                self.db = DatabaseManager()
                self.matcher = ExcelMatcher(self.db)
                self.comparator = ExcelComparator()
                self.db_connected = True
                logger.info("Application initialisée avec succès")
            except Exception as e:
                logger.error(f"Erreur d'initialisation: {str(e)}")
                messagebox.showerror("Erreur", 
                                   f"Erreur d'initialisation:\n{str(e)}")
        else:
            messagebox.showerror("Erreur", 
                               "Modules requis non trouvés. Assurez-vous que les fichiers suivants existent:\n" \
                               "- excel_matcher.py\n- database_manager.py\n- excel_comparator.py\n- gui/tabs/...")
        
        self.setup_ui()
    
    def setup_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 1. Onglet Correspondance DB
        self.db_tab = DbMatchTab(notebook, self)
        notebook.add(self.db_tab, text="Correspondance Base de Données")
        
        # 2. Onglet Comparaison Excel
        self.compare_tab = CompareTab(notebook, self)
        notebook.add(self.compare_tab, text="Comparaison Excel")

        # 3. Onglet Batch
        self.batch_tab = BatchTab(notebook, self)
        notebook.add(self.batch_tab, text="Traitement par Lot")

        # 4. Onglet Tableau de Bord
        # Note: AnalyticsDashboard est défini dans analytics_dashboard.py
        # Il s'attend à `parent` dans __init__.
        self.dashboard = AnalyticsDashboard(notebook)
        notebook.add(self.dashboard, text="Tableau de Bord")

        # 5. Onglet Paramètres
        self.settings_tab = SettingsTab(notebook, self)
        notebook.add(self.settings_tab, text="Paramètres")
        
        # 6. Onglet À propos
        self.about_tab = AboutTab(notebook)
        notebook.add(self.about_tab, text="À propos")
        
        # Style global
        style = ttk.Style()
        style.configure("Accent.TButton", foreground='white', background='#0078D7')
    
    def on_db_connection_changed(self, connected):
        """Callback appelé quand l'état de la connexion DB change"""
        self.db_connected = connected
        
        # Mettre à jour les onglets dépendants
        if hasattr(self, 'db_tab'):
            self.db_tab.update_connection_status(connected)
            
        if hasattr(self, 'batch_tab'):
            self.batch_tab.update_connection_status(connected)

    def on_closing(self):
        if messagebox.askokcancel("Quitter", "Voulez-vous quitter l'application?"):
            if hasattr(self, 'db') and self.db:
                self.db.close()
            logger.info("Fermeture de l'application")
            self.root.destroy()

def main():
    root = tk.Tk()
    app = ExcelMatcherApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
