import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import glob
import os
import threading
from utils import logger

class BatchTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        # Variables
        self.batch_input_dir = tk.StringVar()
        self.batch_output_dir = tk.StringVar()
        self.batch_status = tk.StringVar(value="Prêt")
        self.batch_progress_val = tk.DoubleVar(value=0)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'onglet de traitement par lot"""
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        main_frame.columnconfigure(1, weight=1)
        
        title_label = ttk.Label(main_frame, text="Traitement par Lot (Dossiers)", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Dossier source
        input_frame = ttk.LabelFrame(main_frame, text="1. Dossier Source (Contenant les Excel)", padding="10")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        input_frame.columnconfigure(1, weight=1)
        
        ttk.Label(input_frame, text="Dossier:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(input_frame, textvariable=self.batch_input_dir, width=60).grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(input_frame, text="Parcourir", command=lambda: self.browse_directory(self.batch_input_dir)).grid(row=0, column=2, padx=5, pady=5)
        
        # Dossier destination
        output_frame = ttk.LabelFrame(main_frame, text="2. Dossier de Destination", padding="10")
        output_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Dossier:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(output_frame, textvariable=self.batch_output_dir, width=60).grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(output_frame, text="Parcourir", command=lambda: self.browse_directory(self.batch_output_dir)).grid(row=0, column=2, padx=5, pady=5)
        
        # Info
        info_text = "L'application traitera tous les fichiers .xlsx et .xls du dossier source\net les enregistrera avec le suffixe '_traité' dans le dossier de destination."
        ttk.Label(main_frame, text=info_text, justify=tk.LEFT).grid(row=3, column=0, columnspan=3, pady=10, sticky=tk.W)
        
        # Bouton Lancer
        self.batch_btn = ttk.Button(main_frame, text="Lancer le traitement par lot", 
                                   command=self.start_batch_processing, style="Accent.TButton",
                                   state='normal' if self.app.db_connected else 'disabled')
        self.batch_btn.grid(row=4, column=0, columnspan=3, pady=20)
        
        # Progrès
        self.batch_progress = ttk.Progressbar(main_frame, orient=tk.HORIZONTAL, length=100, mode='determinate', variable=self.batch_progress_val)
        self.batch_progress.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Statut
        status_frame = ttk.LabelFrame(main_frame, text="Statut Global", padding="10")
        status_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        ttk.Label(status_frame, textvariable=self.batch_status).grid(row=0, column=0, sticky=tk.W)
        
        # Journal
        log_frame = ttk.LabelFrame(main_frame, text="Journal de bord", padding="10")
        log_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.batch_log = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, height=15)
        self.batch_log.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.rowconfigure(7, weight=1)

    def browse_directory(self, var):
        directory = filedialog.askdirectory()
        if directory:
            var.set(directory)

    def start_batch_processing(self):
        if not self.batch_input_dir.get() or not self.batch_output_dir.get():
            messagebox.showwarning("Avertissement", "Veuillez sélectionner les dossiers source et destination.")
            return
        
        if not self.app.matcher:
            messagebox.showerror("Erreur", "Module de correspondance non disponible")
            return

        self.batch_log.delete(1.0, tk.END)
        self.batch_btn.config(state='disabled')
        threading.Thread(target=self.run_batch, daemon=True).start()

    def run_batch(self):
        try:
            input_dir = self.batch_input_dir.get()
            output_dir = self.batch_output_dir.get()
            
            # Lister les fichiers
            files = []
            for ext in ('*.xlsx', '*.xls'):
                files.extend(glob.glob(os.path.join(input_dir, ext)))
            
            if not files:
                self.batch_status.set("Aucun fichier Excel trouvé.")
                self.after(0, lambda: self.batch_btn.config(state='normal'))
                return

            total_files = len(files)
            self.batch_status.set(f"Traitement de {total_files} fichiers...")
            logger.info(f"Début du traitement par lot: {total_files} fichiers")
            
            total_matched = 0
            total_unmatched = 0
            total_suggestions = 0

            for i, file_path in enumerate(files):
                file_name = os.path.basename(file_path)
                self.log_batch(f"[{i+1}/{total_files}] Traitement de: {file_name}...")
                
                try:
                    output_df, matched, rest = self.app.matcher.process_excel_file(file_path)
                    
                    # Recalculer les stats précises à partir du DF pour le dashboard
                    suggestions = len(output_df[output_df['STATUT'] == 'SUGGESTION'])
                    truly_unmatched = len(output_df[output_df['STATUT'] == 'NON TROUVE'])
                    
                    total_matched += matched
                    total_unmatched += truly_unmatched
                    total_suggestions += suggestions

                    # Sauvegarde
                    base_name = os.path.splitext(file_name)[0]
                    out_path = os.path.join(output_dir, f"{base_name}_traité.xlsx")
                    self.app.matcher.save_to_excel(output_df, out_path)
                    
                    self.log_batch(f"   -> Succès: {matched}, Suggestions: {suggestions}, Non trouvés: {truly_unmatched}")
                except Exception as e:
                    logger.error(f"Erreur batch sur {file_name}: {e}")
                    self.log_batch(f"   -> ERREUR: {str(e)}")
                
                # Update progress
                progress = ((i + 1) / total_files) * 100
                self.after(0, lambda p=progress: self.batch_progress_val.set(p))
                
                # Mise à jour du dashboard en temps réel
                self.after(0, lambda m=total_matched, u=total_unmatched, s=total_suggestions: 
                                self.app.dashboard.update_charts(m, u, s))

            self.batch_status.set("Traitement par lot terminé!")
            self.log_batch("\n" + "="*30 + "\nBATCH TERMINE AVEC SUCCES")
            messagebox.showinfo("Batch", f"Traitement de {total_files} fichiers terminé!")
            
        except Exception as e:
            logger.error(f"Erreur fatale batch: {e}")
            self.batch_status.set("Erreur fatale lors du batch")
        finally:
            self.after(0, lambda: self.batch_btn.config(state='normal'))

    def log_batch(self, message):
        self.after(0, lambda: self.batch_log.insert(tk.END, message + "\n"))
        self.after(0, lambda: self.batch_log.see(tk.END))

    def update_connection_status(self, connected):
        """Met à jour l'état du bouton selon la connexion"""
        state = 'normal' if connected else 'disabled'
        self.batch_btn.config(state=state)