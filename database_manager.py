import mysql.connector
from mysql.connector import Error
import json
import pandas as pd
import time
from utils import logger

class DatabaseManager:
    def __init__(self, config_file='config.json'):
        self.config_file = config_file
        self.load_config(config_file)
        self.connection = None
        self.connect()
    
    def load_config(self, config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.db_config = config['mysql']
        except FileNotFoundError:
            logger.warning(f"Fichier {config_file} non trouvé, utilisation des valeurs par défaut")
            self.db_config = {
                'host': 'localhost',
                'user': 'root',
                'password': '',
                'database': 'etudiants_db',
                'port': 3306
            }
        except Exception as e:
            logger.error(f"Erreur lors du chargement de la configuration: {e}")
            self.db_config = {}

    def connect(self):
        try:
            if self.connection and self.connection.is_connected():
                return

            self.connection = mysql.connector.connect(
                host=self.db_config.get('host', 'localhost'),
                user=self.db_config.get('user', 'root'),
                password=self.db_config.get('password', ''),
                database=self.db_config.get('database', 'etudiants_db'),
                port=self.db_config.get('port', 3306),
                auth_plugin='mysql_native_password'
            )
            logger.info("Connexion à MySQL réussie")
            
        except Error as e:
            logger.error(f"Erreur de connexion: {e}")
            self.connection = None
            # Don't raise here to allow the app to start even if DB is down initially
            
    def ensure_connection(self):
        """Vérifie la connexion et tente de se reconnecter si nécessaire."""
        if self.connection is None or not self.connection.is_connected():
            logger.info("Connexion perdue. Tentative de reconnexion...")
            self.connect()
            
    def execute_query(self, query, params=None, fetchone=False):
        try:
            self.ensure_connection()
            if self.connection is None:
                raise Exception("Impossible d'établir une connexion à la base de données.")

            cursor = self.connection.cursor(dictionary=True)

            # MySQL connector uses %s, replace ? if present (SQLite style)
            if '?' in query:
                query = query.replace('?', '%s')

            if params is None:
                params = ()
            elif not isinstance(params, (tuple, list)):
                params = (params,)

            cursor.execute(query, params)

            result = cursor.fetchone() if fetchone else cursor.fetchall()
            cursor.close()
            return result

        except Error as e:
            logger.error(f"Erreur execute_query: {e}")
            logger.debug(f"Query: {query}")
            logger.debug(f"Params: {params}")
            return None
        except Exception as e:
            logger.error(f"Erreur inattendue dans execute_query: {e}")
            return None

    def find_student_by_code(self, code):
        """Trouver un étudiant par COD_NNE_IND (correspond au 'Code' du fichier d'entrée)"""
        try:
            # ensure_connection is called inside execute_query, but we use cursor directly here in original code.
            # Ideally we should refactor to use execute_query or ensure connection here.
            
            query = """
            SELECT COD_ETU, COD_NNE_IND, LIB_NOM_PAT_IND, LIB_PR1_IND
            FROM etudiants 
            WHERE COD_NNE_IND = %s
            """
            return self.execute_query(query, (code,), fetchone=True)
            
        except Error as e:
            logger.error(f"Erreur recherche étudiant: {e}")
            return None
    
    def find_student_by_cinetu(self, code_etu):
        """Trouver un étudiant par COD_ETU"""
        try:
            query = """
            SELECT COD_ETU, COD_NNE_IND, LIB_NOM_PAT_IND, LIB_PR1_IND
            FROM etudiants 
            WHERE COD_ETU = %s
            """
            return self.execute_query(query, (code_etu,), fetchone=True)
            
        except Error as e:
            logger.error(f"Erreur recherche étudiant: {e}")
            return None
    
    def get_all_students(self):
        """Récupérer tous les étudiants pour vérification"""
        try:
            query = """
            SELECT COD_ETU, COD_NNE_IND, LIB_NOM_PAT_IND, LIB_PR1_IND 
            FROM etudiants 
            ORDER BY LIB_NOM_PAT_IND
            """
            return self.execute_query(query)
            
        except Error as e:
            logger.error(f"Erreur récupération étudiants: {e}")
            return []
    
    def update_config(self, new_config):
        """Met à jour la configuration et tente de se reconnecter."""
        self.db_config = new_config
        # Close old connection if exists
        self.close()
        # Save to file
        try:
            with open(self.config_file, 'r') as f:
                full_config = json.load(f)
            
            full_config['mysql'] = new_config
            
            with open(self.config_file, 'w') as f:
                json.dump(full_config, f, indent=4)
                
            logger.info("Configuration mise à jour et sauvegardée.")
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde de la configuration: {e}")
            
        # Reconnect with new config
        self.connect()
        return self.connection is not None and self.connection.is_connected()

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Connexion MySQL fermée")