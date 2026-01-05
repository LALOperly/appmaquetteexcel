import tkinter as tk
from tkinter import ttk, messagebox
from database_manager import DatabaseManager

class SettingsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        
        # Variables de configuration DB
        self.db_host = tk.StringVar()
        self.db_user = tk.StringVar()
        self.db_password = tk.StringVar()
        self.db_name = tk.StringVar()
        self.db_port = tk.StringVar()

        if self.app.db:
            config = self.app.db.db_config
            self.db_host.set(config.get('host', 'localhost'))
            self.db_user.set(config.get('user', 'root'))
            self.db_password.set(config.get('password', ''))
            self.db_name.set(config.get('database', 'etudiants_db'))
            self.db_port.set(str(config.get('port', '3306')))
            
        self.setup_ui()

    def setup_ui(self):
        """Configure l'onglet Paramètres"""
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(main_frame, text="Configuration de la Base de Données", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))

        # Formulaire de configuration
        form_frame = ttk.LabelFrame(main_frame, text="Paramètres de connexion MySQL", padding="20")
        form_frame.pack(fill=tk.X, pady=10)

        # Host
        ttk.Label(form_frame, text="Hôte (Host):").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(form_frame, textvariable=self.db_host, width=40).grid(row=0, column=1, padx=10, pady=5)

        # Port
        ttk.Label(form_frame, text="Port:").grid(row=0, column=2, sticky=tk.W, pady=5, padx=(20, 0))
        ttk.Entry(form_frame, textvariable=self.db_port, width=10).grid(row=0, column=3, padx=10, pady=5)

        # User
        ttk.Label(form_frame, text="Utilisateur (User):").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(form_frame, textvariable=self.db_user, width=40).grid(row=1, column=1, padx=10, pady=5)

        # Password
        ttk.Label(form_frame, text="Mot de passe:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(form_frame, textvariable=self.db_password, show="*", width=40).grid(row=2, column=1, padx=10, pady=5)

        # Database Name
        ttk.Label(form_frame, text="Base de données:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(form_frame, textvariable=self.db_name, width=40).grid(row=3, column=1, padx=10, pady=5)

        # Boutons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)

        ttk.Button(btn_frame, text="Test de Connexion", command=self.test_connection).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Sauvegarder", command=self.save_settings, style="Accent.TButton").pack(side=tk.LEFT, padx=10)

    def test_connection(self):
        """Tester la connexion avec les paramètres actuels"""
        try:
            temp_config = {
                'host': self.db_host.get(),
                'user': self.db_user.get(),
                'password': self.db_password.get(),
                'database': self.db_name.get(),
                'port': int(self.db_port.get())
            }
            
            # Utiliser une nouvelle instance juste pour le test
            test_db = DatabaseManager.__new__(DatabaseManager)
            test_db.db_config = temp_config
            test_db.connection = None
            test_db.connect()
            
            if test_db.connection and test_db.connection.is_connected():
                messagebox.showinfo("Succès", "Connexion à la base de données réussie!")
                test_db.close()
            else:
                messagebox.showerror("Erreur", "Impossible de se connecter à la base de données.")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec du test de connexion:\n{str(e)}")

    def save_settings(self):
        """Sauvegarder les paramètres dans config.json"""
        if not self.app.db:
            messagebox.showerror("Erreur", "Gestionnaire de base de données non initialisé")
            return

        try:
            new_config = {
                'host': self.db_host.get(),
                'user': self.db_user.get(),
                'password': self.db_password.get(),
                'database': self.db_name.get(),
                'port': int(self.db_port.get())
            }
            
            success = self.app.db.update_config(new_config)
            
            if success:
                messagebox.showinfo("Succès", "Configuration sauvegardée et connexion mise à jour!")
                self.app.on_db_connection_changed(True)
            else:
                messagebox.showwarning("Attention", "Configuration sauvegardée mais la connexion a échoué.")
                self.app.on_db_connection_changed(False)
                
        except ValueError:
            messagebox.showerror("Erreur", "Le port doit être un nombre entier")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")
