import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import pandas as pd
import threading
import os
from datetime import datetime
from utils import logger

class CompareTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        # Variables
        self.compare_file1 = tk.StringVar()
        self.compare_file2 = tk.StringVar()
        self.compare_output = tk.StringVar()
        self.compare_status = tk.StringVar(value="Prêt")
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configure l'onglet de comparaison Excel"""
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        main_frame.columnconfigure(1, weight=1)
        
        # Titre
        title_label = ttk.Label(main_frame, text="Comparaison de Fichiers Excel", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # section Fichier 1 (Maquette)
        file1_frame = ttk.LabelFrame(main_frame, text="1. Fichier Excel Maquette", padding="10")
        file1_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        file1_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file1_frame, text="Fichier Maquette (ex: M22GESE.xls):").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        file1_entry = ttk.Entry(file1_frame, textvariable=self.compare_file1, width=60)
        file1_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        browse_file1_btn = ttk.Button(file1_frame, text="Parcourir", 
                                     command=lambda: self.browse_compare_file(1))
        browse_file1_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # section Fichier 2 (À comparer)
        file2_frame = ttk.LabelFrame(main_frame, text="2. Fichier Excel à Comparer", padding="10")
        file2_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        file2_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file2_frame, text="Fichier à comparer:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        file2_entry = ttk.Entry(file2_frame, textvariable=self.compare_file2, width=60)
        file2_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        browse_file2_btn = ttk.Button(file2_frame, text="Parcourir", 
                                     command=lambda: self.browse_compare_file(2))
        browse_file2_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # section Fichier de sortie
        output_frame = ttk.LabelFrame(main_frame, text="3. Fichier de Résultat", padding="10")
        output_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Fichier de sortie:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        output_entry = ttk.Entry(output_frame, textvariable=self.compare_output, width=60)
        output_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        browse_output_btn = ttk.Button(output_frame, text="Parcourir", 
                                      command=lambda: self.browse_compare_output())
        browse_output_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # Information
        info_frame = ttk.LabelFrame(main_frame, text="Information", padding="10")
        info_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        info_text = "Les fichiers doivent contenir une colonne avec les codes (Numéro, Code, etc.)\n" \
                   "La comparaison se basera sur cette colonne pour trouver les correspondances."
        ttk.Label(info_frame, text=info_text).grid(row=0, column=0, sticky=tk.W)
        
        # Boutons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        preview_btn = ttk.Button(button_frame, text="Aperçu Fichiers", 
                                command=self.preview_compare_files)
        preview_btn.grid(row=0, column=0, padx=5)
        
        compare_btn = ttk.Button(button_frame, text="Comparer les Fichiers", 
                                command=self.start_comparison, style="Accent.TButton")
        compare_btn.grid(row=0, column=1, padx=5)
        
        # Progress bar
        self.compare_progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.compare_progress.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Statut
        status_frame = ttk.LabelFrame(main_frame, text="Statut", padding="10")
        status_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        status_label = ttk.Label(status_frame, textvariable=self.compare_status)
        status_label.grid(row=0, column=0, sticky=tk.W)
        
        # Rapport
        report_frame = ttk.LabelFrame(main_frame, text="Rapport de Comparaison", padding="10")
        report_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        report_frame.columnconfigure(0, weight=1)
        report_frame.rowconfigure(0, weight=1)
        
        self.compare_report_text = scrolledtext.ScrolledText(report_frame, wrap=tk.WORD, height=15)
        self.compare_report_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.rowconfigure(8, weight=1)

    def browse_compare_file(self, file_num):
        """Parcourir pour sélectionner un fichier à comparer"""
        filetypes = [
            ('Fichiers Excel', '*.xlsx *.xls *.xlsm'),
            ('Tous les fichiers', '*.*')
        ]
        
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            if file_num == 1:
                self.compare_file1.set(filename)
            else:
                self.compare_file2.set(filename)
            
            if self.compare_file1.get() and self.compare_file2.get():
                base_name1 = os.path.splitext(os.path.basename(self.compare_file1.get()))[0]
                base_name2 = os.path.splitext(os.path.basename(self.compare_file2.get()))[0]
                default_output = f"comparaison_{{base_name1}}_vs_{{base_name2}}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
                self.compare_output.set(default_output)
    
    def browse_compare_output(self):
        """Parcourir pour sélectionner le fichier de sortie"""
        filetypes = [('Fichiers Excel', '*.xlsx'), ('Tous les fichiers', '*.*')]
        filename = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=filetypes)
        if filename:
            self.compare_output.set(filename)
    
    def preview_compare_files(self):
        """Afficher un aperçu des deux fichiers à comparer"""
        files = []
        if self.compare_file1.get():
            files.append(("Fichier Maquette", self.compare_file1.get()))
        if self.compare_file2.get():
            files.append(("Fichier à Comparer", self.compare_file2.get()))
        
        if not files:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner au moins un fichier")
            return
        
        for title, filepath in files:
            try:
                df = pd.read_excel(filepath)
                
                preview_window = tk.Toplevel(self)
                preview_window.title(f"Aperçu - {{title}}")
                preview_window.geometry("800x400")
                
                tree_frame = ttk.Frame(preview_window)
                tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                tree = ttk.Treeview(tree_frame)
                
                tree["columns"] = list(df.columns)
                tree["show"] = "headings"
                
                for col in df.columns:
                    tree.heading(col, text=col)
                    tree.column(col, width=100)
                
                for i, row in df.head(30).iterrows():
                    tree.insert("", "end", values=list(row))
                
                vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
                hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
                tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
                
                vsb.pack(side=tk.RIGHT, fill=tk.Y)
                hsb.pack(side=tk.BOTTOM, fill=tk.X)
                tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
                
                info_label = ttk.Label(preview_window, 
                                      text=f"{title} | Colonnes: {{list(df.columns)}} | Lignes: {{len(df)}}")
                info_label.pack(pady=5)
                
            except Exception as e:
                logger.error(f"Erreur preview_compare_files ({title}): {{e}}")
                messagebox.showerror("Erreur", f"Impossible de lire {title}:\n{{str(e)}}")
    
    def start_comparison(self):
        """Démarrer la comparaison des fichiers Excel"""
        if not self.compare_file1.get() or not self.compare_file2.get():
            messagebox.showwarning("Avertissement", "Veuillez sélectionner les deux fichiers à comparer")
            return
        
        if not self.compare_output.get():
            messagebox.showwarning("Avertissement", "Veuillez spécifier un fichier de sortie")
            return
        
        if not self.app.comparator:
            messagebox.showerror("Erreur", "Module de comparaison non disponible")
            return
     
        compare_thread = threading.Thread(target=self.process_comparison, daemon=True)
        compare_thread.start()
    
    def process_comparison(self):
        """Traiter la comparaison des fichiers"""
        try:
            self.after(0, self.start_compare_progress)
            self.compare_status.set("Comparaison en cours...")
            
            comparison_df, stats, report = self.app.comparator.compare_excel_files(
                self.compare_file1.get(),
                self.compare_file2.get()
            )
            
            success = self.app.comparator.save_comparison_result(
                comparison_df,
                self.compare_output.get()
            )
            
            if success:
                self.after(0, lambda: self.display_compare_report(report))
                self.after(0, lambda: self.show_comparison_result(comparison_df))
                
                self.compare_status.set("Comparaison terminée avec succès")
                messagebox.showinfo("Succès", 
                                  f"Comparaison terminée!\n" 
                                  f"Correspondances: {{stats['matching_rows']}}\n" 
                                  f"Fichier de résultat généré.")
            else:
                self.compare_status.set("Erreur lors de la sauvegarde")
                messagebox.showerror("Erreur", "Impossible de sauvegarder le résultat")
            
        except Exception as e:
            logger.error(f"Erreur process_comparison: {{e}}")
            self.compare_status.set("Erreur lors de la comparaison")
            messagebox.showerror("Erreur", f"Erreur de comparaison:\n{{str(e)}}")
        finally:
            self.after(0, self.stop_compare_progress)
    
    def display_compare_report(self, report):
        """Afficher le rapport de comparaison"""
        self.compare_report_text.delete(1.0, tk.END)
        self.compare_report_text.insert(1.0, report)
    
    def show_comparison_result(self, comparison_df):
        """Afficher le résultat de la comparaison"""
        result_window = tk.Toplevel(self)
        result_window.title("Résultat de la Comparaison")
        result_window.geometry("1000x600")
        
        # Frame pour Treeview
        tree_frame = ttk.Frame(result_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Treeview
        tree = ttk.Treeview(tree_frame)
        
        # Configurer les colonnes
        tree["columns"] = list(comparison_df.columns)
        tree["show"] = "headings"
        
        for col in comparison_df.columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
    
        for i, row in comparison_df.iterrows():
            values = list(row)
            item_id = tree.insert("", "end", values=values)
            
            statut = values[comparison_df.columns.get_loc('Statut')] if 'Statut' in comparison_df.columns else ''
            
            if statut == 'CORRESPOND':
                tree.item(item_id, tags=('match',))
            elif statut == 'UNIQUEMENT FICHIER1':
                tree.item(item_id, tags=('only1',))
            elif statut == 'UNIQUEMENT FICHIER2':
                tree.item(item_id, tags=('only2',))
        
        tree.tag_configure('match', background='#ccffcc')  
        tree.tag_configure('only1', background='#ffebcc')  
        tree.tag_configure('only2', background='#ffe6e6') 
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        export_frame = ttk.Frame(result_window)
        export_frame.pack(pady=10)
        
        ttk.Button(export_frame, text="Ouvrir dans Excel", 
                  command=lambda: os.startfile(self.compare_output.get())).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(export_frame, text="Copier le rapport", 
                  command=self.copy_comparison_report).pack(side=tk.LEFT, padx=5)
    
    def copy_comparison_report(self):
        """Copier le rapport de comparaison dans le presse-papier"""
        report = self.compare_report_text.get(1.0, tk.END)
        self.clipboard_clear()
        self.clipboard_append(report)
        self.compare_status.set("Rapport copié dans le presse-papier")
    
    def start_compare_progress(self):
        self.compare_progress.start()
    
    def stop_compare_progress(self):
        self.compare_progress.stop()
