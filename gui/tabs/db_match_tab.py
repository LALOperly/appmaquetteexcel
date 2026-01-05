import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import pandas as pd
import threading
import os
from datetime import datetime
from utils import logger
from pdf_generator import PDFReportGenerator

class DbMatchTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        # Variables
        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.status_text = tk.StringVar(value="Prêt" if self.app.db_connected else "Erreur d'initialisation")
        self.matched_count = tk.IntVar(value=0)
        self.unmatched_count = tk.IntVar(value=0)
        self.total_count = tk.IntVar(value=0)
        self.last_results = None  # To store (stats, discrepancies_df) for PDF export
        
        self.setup_ui()

    def setup_ui(self):
        """Configure l'onglet de correspondance avec la base de données"""
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        main_frame.columnconfigure(1, weight=1)
        
        # Titre
        title_label = ttk.Label(main_frame, text="Correspondance Excel ↔ Base de Données", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 1. Fichier Excel d'Entrée
        input_frame = ttk.LabelFrame(main_frame, text="1. Fichier Excel d'Entrée", padding="10")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        input_frame.columnconfigure(1, weight=1)
        
        ttk.Label(input_frame, text="Fichier:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        input_entry = ttk.Entry(input_frame, textvariable=self.input_file, width=60)
        input_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        self.browse_input_btn = ttk.Button(input_frame, text="Parcourir", 
                                     command=self.browse_input_file, 
                                     state='normal' if self.app.db_connected else 'disabled')
        self.browse_input_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # 2. Fichier Excel de Sortie
        output_frame = ttk.LabelFrame(main_frame, text="2. Fichier Excel de Sortie", padding="10")
        output_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Fichier:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        output_entry = ttk.Entry(output_frame, textvariable=self.output_file, width=60)
        output_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        self.browse_output_btn = ttk.Button(output_frame, text="Parcourir", 
                                      command=self.browse_output_file, 
                                      state='normal' if self.app.db_connected else 'disabled')
        self.browse_output_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # Format Requis
        format_frame = ttk.LabelFrame(main_frame, text="Format Requis du Fichier d'Entrée", padding="10")
        format_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        format_text = "Le fichier Excel doit contenir les colonnes:\n" \
                     "• Code (correspond à COD_NNE_IND dans la base)\n" \
                     "• Nom (pour référence)\n" \
                     "• Prenom (pour référence)"
        
        ttk.Label(format_frame, text=format_text).grid(row=0, column=0, sticky=tk.W)
        
        # Boutons d'action
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=20)
        
        self.preview_btn = ttk.Button(button_frame, text="Aperçu Entrée", 
                                command=self.preview_input, 
                                state='normal' if self.app.db_connected else 'disabled')
        self.preview_btn.grid(row=0, column=0, padx=5)
        
        self.process_btn = ttk.Button(button_frame, text="Traiter et Générer", 
                                command=self.start_processing, 
                                style="Accent.TButton",
                                state='normal' if self.app.db_connected else 'disabled')
        self.process_btn.grid(row=0, column=1, padx=5)
        
        self.preview_output_btn = ttk.Button(button_frame, text="Aperçu Sortie", 
                                            command=self.preview_output, 
                                            state='disabled')
        self.preview_output_btn.grid(row=0, column=2, padx=5)

        self.export_pdf_btn = ttk.Button(button_frame, text="Exporter PDF",
                                         command=self.export_pdf,
                                         state='disabled')
        self.export_pdf_btn.grid(row=0, column=3, padx=5)
        
        # Barre de progression
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Statut
        status_frame = ttk.LabelFrame(main_frame, text="Statut", padding="10")
        status_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        status_frame.columnconfigure(0, weight=1)
        
        status_label = ttk.Label(status_frame, textvariable=self.status_text)
        status_label.grid(row=0, column=0, sticky=tk.W)
        
        # Résultats stats
        stats_frame = ttk.LabelFrame(main_frame, text="Résultats", padding="10")
        stats_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(stats_frame, text="Total lignes:").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(stats_frame, textvariable=self.total_count).grid(row=0, column=1, padx=10, sticky=tk.W)
        
        ttk.Label(stats_frame, text="Correspondances:").grid(row=0, column=2, sticky=tk.W, padx=(20,0))
        ttk.Label(stats_frame, textvariable=self.matched_count, foreground="green").grid(row=0, column=3, padx=10, sticky=tk.W)
        
        ttk.Label(stats_frame, text="Non trouvés:").grid(row=0, column=4, sticky=tk.W, padx=(20,0))
        ttk.Label(stats_frame, textvariable=self.unmatched_count, foreground="red").grid(row=0, column=5, padx=10, sticky=tk.W)
        
        # Rapport
        report_frame = ttk.LabelFrame(main_frame, text="Rapport", padding="10")
        report_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        report_frame.columnconfigure(0, weight=1)
        report_frame.rowconfigure(0, weight=1)
        
        self.report_text = scrolledtext.ScrolledText(report_frame, wrap=tk.WORD, height=10)
        self.report_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.rowconfigure(8, weight=1)

    def update_connection_status(self, connected):
        """Met à jour l'état des boutons selon la connexion"""
        state = 'normal' if connected else 'disabled'
        self.browse_input_btn.config(state=state)
        self.browse_output_btn.config(state=state)
        self.preview_btn.config(state=state)
        self.process_btn.config(state=state)
        
        if connected:
            self.status_text.set("Prêt")
        else:
            self.status_text.set("Erreur de connexion DB")

    def browse_input_file(self):
        filetypes = [
            ('Fichiers Excel', '*.xlsx *.xls'),
            ('Tous les fichiers', '*.*')
        ]
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.input_file.set(filename)
            self.status_text.set(f"Fichier d'entrée: {os.path.basename(filename)}")
            logger.info(f"Fichier d'entrée sélectionné: {filename}")
            
            base_name = os.path.splitext(os.path.basename(filename))[0]
            default_output = f"{base_name}_correspondance_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
            self.output_file.set(default_output)
    
    def browse_output_file(self):
        filetypes = [('Fichiers Excel', '*.xlsx'), ('Tous les fichiers', '*.*')]
        filename = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=filetypes)
        if filename:
            self.output_file.set(filename)
    
    def preview_input(self):
        if not self.input_file.get():
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un fichier d'entrée")
            return
        
        try:
            df = pd.read_excel(self.input_file.get())
            
            preview_window = tk.Toplevel(self)
            preview_window.title("Aperçu Fichier d'Entrée")
            preview_window.geometry("800x500")
            
            tree_frame = ttk.Frame(preview_window)
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            vsb = ttk.Scrollbar(tree_frame, orient="vertical")
            hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
            
            tree = ttk.Treeview(tree_frame, yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            vsb.config(command=tree.yview)
            hsb.config(command=tree.xview)
            
            tree["columns"] = list(df.columns)
            tree["show"] = "headings"
            
            for col in df.columns:
                tree.heading(col, text=col)
                tree.column(col, width=100)
            
            for i, row in df.head(50).iterrows():
                tree.insert("", "end", values=list(row))
            
            vsb.pack(side=tk.RIGHT, fill=tk.Y)
            hsb.pack(side=tk.BOTTOM, fill=tk.X)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            info_label = ttk.Label(preview_window, 
                                  text=f"Colonnes: {list(df.columns)} | Lignes: {len(df)} (affichées: {min(50, len(df))})")
            info_label.pack(pady=5)
            
        except Exception as e:
            logger.error(f"Erreur preview_input: {e}")
            messagebox.showerror("Erreur", f"Impossible de lire le fichier:\n{str(e)}")
    
    def start_processing(self):
        if not self.input_file.get():
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un fichier d'entrée")
            return
        
        if not self.output_file.get():
            messagebox.showwarning("Avertissement", "Veuillez spécifier un fichier de sortie")
            return
        
        if not self.app.matcher:
            messagebox.showerror("Erreur", "Module de correspondance non disponible")
            return
        
        process_thread = threading.Thread(target=self.process_file, daemon=True)
        process_thread.start()
    
    def process_file(self):
        try:
            self.after(0, self.start_progress)
            self.status_text.set("Traitement en cours...")
            
            output_df, matched, unmatched = self.app.matcher.process_excel_file(self.input_file.get())
            
            suggestions = len(output_df[output_df['STATUT'] == 'SUGGESTION'])
            truly_unmatched = len(output_df[output_df['STATUT'] == 'NON TROUVE'])
            
            self.after(0, lambda: self.matched_count.set(matched))
            self.after(0, lambda: self.unmatched_count.set(truly_unmatched))
            self.after(0, lambda: self.total_count.set(len(output_df)))
            
            # Mise à jour du dashboard
            self.after(0, lambda: self.app.dashboard.update_charts(matched, truly_unmatched, suggestions))
         
            success = self.app.matcher.save_to_excel(output_df, self.output_file.get())
            
            if success:
                # Store results for PDF export
                self.last_results = {
                    'stats': {
                        'matched': matched,
                        'unmatched': truly_unmatched,
                        'suggestions': suggestions,
                        'total': len(output_df)
                    },
                    'df': output_df
                }
                
                self.after(0, lambda: self.preview_output_btn.config(state='normal'))
                self.after(0, lambda: self.export_pdf_btn.config(state='normal'))
            
                report = self.app.matcher.generate_summary_report(
                    self.input_file.get(), 
                    matched, 
                    truly_unmatched + suggestions, 
                    self.output_file.get()
                )
                
                self.after(0, lambda: self.display_report(report))
                
                self.status_text.set("Traitement terminé avec succès")
                messagebox.showinfo("Succès", 
                                  f"Fichier généré avec succès!\n"
                                  f"Trouvés: {matched}\n"
                                  f"Suggestions: {suggestions}\n"
                                  f"Non trouvés: {truly_unmatched}")
            else:
                self.status_text.set("Erreur lors de la sauvegarde")
                messagebox.showerror("Erreur", "Impossible de sauvegarder le fichier de sortie")
            
        except Exception as e:
            logger.error(f"Erreur process_file: {e}")
            self.status_text.set("Erreur lors du traitement")
            messagebox.showerror("Erreur", f"Erreur de traitement:\n{str(e)}")
        finally:
            self.after(0, self.stop_progress)
    
    def display_report(self, report):
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report)
    
    def preview_output(self):
        if not self.output_file.get() or not os.path.exists(self.output_file.get()):
            messagebox.showwarning("Avertissement", "Aucun fichier de sortie disponible")
            return
        
        try:
            df = pd.read_excel(self.output_file.get())
            
            preview_window = tk.Toplevel(self)
            preview_window.title("Aperçu Fichier de Sortie")
            preview_window.geometry("900x500")
            
            tree_frame = ttk.Frame(preview_window)
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            vsb = ttk.Scrollbar(tree_frame, orient="vertical")
            hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
            
            tree = ttk.Treeview(tree_frame, yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            vsb.config(command=tree.yview)
            hsb.config(command=tree.xview)
            
            tree["columns"] = list(df.columns)
            tree["show"] = "headings"
            
            for col in df.columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            for i, row in df.iterrows():
                values = list(row)
                item_id = tree.insert("", "end", values=values)
                
                if len(values) > 0 and values[0] == "NON TROUVE":
                    tree.item(item_id, tags=('not_found',))
            
            tree.tag_configure('not_found', background='#ffcccc')
            
            vsb.pack(side=tk.RIGHT, fill=tk.Y)
            hsb.pack(side=tk.BOTTOM, fill=tk.X)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            info_label = ttk.Label(preview_window, 
                                  text=f"Colonnes: {list(df.columns)} | Total lignes: {len(df)}")
            info_label.pack(pady=5)
            
        except Exception as e:
            logger.error(f"Erreur preview_output: {e}")
            messagebox.showerror("Erreur", f"Impossible de lire le fichier:\n{str(e)}")
    
    def export_pdf(self):
        if not self.last_results:
            messagebox.showwarning("Avertissement", "Aucun résultat à exporter. Veuillez d'abord traiter un fichier.")
            return

        filetypes = [('Fichiers PDF', '*.pdf'), ('Tous les fichiers', '*.*')]
        base_name = os.path.splitext(os.path.basename(self.input_file.get()))[0]
        default_output = f"{base_name}_rapport_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf", 
            filetypes=filetypes,
            initialfile=default_output
        )
        
        if filename:
            try:
                # 1. Get Chart Image
                chart_buffer = self.app.dashboard.get_chart_image()
                
                # 2. Get Stats and DF
                stats = self.last_results['stats']
                df = self.last_results['df']
                
                # 3. Extract Discrepancies (NON TROUVE and SUGGESTION)
                # Sort by status (NON TROUVE first) or maybe just filter
                discrepancies_df = df[df['STATUT'].isin(['NON TROUVE', 'SUGGESTION'])].head(20)
                discrepancies = discrepancies_df.to_dict('records')
                
                # 4. Generate PDF
                generator = PDFReportGenerator()
                generator.generate_report(
                    filename=filename,
                    date_str=datetime.now().strftime('%d/%m/%Y %H:%M'),
                    stats=stats,
                    chart_buffer=chart_buffer,
                    discrepancies=discrepancies
                )
                
                messagebox.showinfo("Succès", f"Rapport PDF généré avec succès :\n{filename}")
                logger.info(f"Rapport PDF généré : {filename}")
                
            except Exception as e:
                logger.error(f"Erreur export_pdf: {e}")
                messagebox.showerror("Erreur", f"Impossible de générer le PDF:\n{str(e)}")

    def start_progress(self):
        self.progress.start()
    
    def stop_progress(self):
        self.progress.stop()
