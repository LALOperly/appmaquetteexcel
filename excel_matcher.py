
import pandas as pd
from datetime import datetime
from utils import logger
from thefuzz import process, fuzz

class ExcelMatcher:
    def __init__(self, db_manager):
        self.db = db_manager
        self.all_students_cache = None
        self.student_names_map = {}
    
    def load_student_cache(self):
        """Charger tous les étudiants en mémoire pour la recherche floue"""
        if self.all_students_cache is None:
            logger.info("Chargement du cache des étudiants pour la recherche floue...")
            students = self.db.get_all_students()
            self.all_students_cache = students
            
            # Créer une map "Nom Prenom" -> Etudiant
            self.student_names_map = {}
            for student in students:
                nom = student.get('LIB_NOM_PAT_IND', '') or ''
                prenom = student.get('LIB_PR1_IND', '') or ''
                full_name = f"{nom} {prenom}".strip().upper()
                if full_name:
                    self.student_names_map[full_name] = student
            
            logger.info(f"Cache chargé: {len(self.student_names_map)} étudiants.")

    def find_student_by_code(self, code):
        """Chercher un étudiant par code dans la base de données"""
        query = """
        SELECT COD_ETU,
               COD_NNE_IND,
               LIB_NOM_PAT_IND   AS NOM_IND,
               LIB_PR1_IND       AS PRENOM_IND,
               LIB_VIL_NAI_ETU   AS LIEU_NAI_IND,
               LIB_NOM_IND_ARB   AS NOM_AR_IND,
               LIB_PRN_IND_ARB   AS PRENOM_AR_IND
        FROM etudiants
        WHERE COD_NNE_IND = %s
        """
        return self.db.execute_query(query, (code,), fetchone=True)
    
    def find_student_fuzzy(self, nom, prenom, threshold=85):
        """Recherche floue par nom et prénom"""
        if not self.all_students_cache:
            self.load_student_cache()
            
        full_name_query = f"{nom} {prenom}".strip().upper()
        if not full_name_query:
            return None, 0

        # Utiliser process.extractOne pour trouver le meilleur match
        # choices est la liste des clés (noms complets)
        match = process.extractOne(full_name_query, self.student_names_map.keys(), scorer=fuzz.token_sort_ratio)
        
        if match:
            best_match_name, score = match
            if score >= threshold:
                return self.student_names_map[best_match_name], score
        
        return None, 0

    def process_excel_file(self, input_path):
        """Traiter le fichier Excel et trouver les correspondances"""
        try:
            logger.info(f"Début du traitement du fichier: {input_path}")
            df = pd.read_excel(input_path)
            
       
            code_col = None
            nom_col = None
            prenom_col = None
            
            # trouver les colonnes par nom
            for col in df.columns:
                col_lower = str(col).lower()
                if 'code' in col_lower or 'numéro' in col_lower or 'matricule' in col_lower:
                    code_col = col
                elif 'nom' in col_lower and 'prénom' not in col_lower:
                    nom_col = col
                elif 'prénom' in col_lower or 'prenom' in col_lower:
                    prenom_col = col
            
            
            if code_col is None and len(df.columns) > 0:
                code_col = df.columns[0]
            if nom_col is None and len(df.columns) > 1:
                nom_col = df.columns[1]
            if prenom_col is None and len(df.columns) > 2:
                prenom_col = df.columns[2]
                
            logger.info(f"Colonnes identifiées - Code: {code_col}, Nom: {nom_col}, Prénom: {prenom_col}")
            
            # Précharger le cache si nécessaire
            self.load_student_cache()

            results = []
            matched_count = 0
            unmatched_count = 0
            suggestion_count = 0
            
            for _, row in df.iterrows():
                code = str(row[code_col]) if code_col in row else ""
                nom = str(row[nom_col]) if nom_col in row else ""
                prenom = str(row[prenom_col]) if prenom_col in row else ""
                
                # 1. Tentative de correspondance exacte par CODE
                db_result = self.find_student_by_code(code.strip())
                
                if db_result:
                    student = db_result  
                    results.append({
                        'COD_ETU': student.get('COD_ETU', ''),
                        'CODE': code,
                        'NOM_EXCEL': nom,
                        'PRENOM_EXCEL': prenom,
                        'STATUT': 'TROUVE',
                        'SCORE_MATCH': 100,
                        'NOM_DB': student.get('NOM_IND', ''),
                        'PRENOM_DB': student.get('PRENOM_IND', ''),
                        'DATE_NAISSANCE': student.get('DATE_NAI_IND', ''),
                        'LIEU_NAISSANCE': student.get('LIEU_NAI_IND', ''),
                        'NOM_ARABE': student.get('NOM_AR_IND', ''),
                        'PRENOM_ARABE': student.get('PRENOM_AR_IND', '')
                    })
                    matched_count += 1
                else:
                    # 2. Si pas trouvé, tentative de correspondance floue par NOM/PRENOM
                    fuzzy_student, score = self.find_student_fuzzy(nom, prenom)
                    
                    if fuzzy_student:
                        # Si trouvé via fuzzy match
                        student = fuzzy_student
                        results.append({
                            'COD_ETU': student.get('COD_ETU', ''),
                            'CODE': code, # Code original du fichier Excel (probablement erroné)
                            'NOM_EXCEL': nom,
                            'PRENOM_EXCEL': prenom,
                            'STATUT': 'SUGGESTION', # Nouveau statut
                            'SCORE_MATCH': score,
                            'NOM_DB': student.get('LIB_NOM_PAT_IND', ''),
                            'PRENOM_DB': student.get('LIB_PR1_IND', ''),
                            # Note: get_all_students ne retourne pas toutes les infos, 
                            # on pourrait refaire une requête précise ici si besoin
                            'DATE_NAISSANCE': '', 
                            'LIEU_NAISSANCE': '',
                            'NOM_ARABE': '',
                            'PRENOM_ARABE': ''
                        })
                        suggestion_count += 1
                    else:
                        # Vraiment pas trouvé
                        results.append({
                            'COD_ETU': '',
                            'CODE': code,
                            'NOM_EXCEL': nom,
                            'PRENOM_EXCEL': prenom,
                            'STATUT': 'NON TROUVE',
                            'SCORE_MATCH': 0,
                            'NOM_DB': '',
                            'PRENOM_DB': '',
                            'DATE_NAISSANCE': '',
                            'LIEU_NAISSANCE': '',
                            'NOM_ARABE': '',
                            'PRENOM_ARABE': ''
                        })
                        unmatched_count += 1
            
        
            result_df = pd.DataFrame(results)
            logger.info(f"Traitement terminé. Correspondances: {matched_count}, Suggestions: {suggestion_count}, Non trouvés: {unmatched_count}")
            
            return result_df, matched_count, unmatched_count + suggestion_count # On groupe suggestions dans "non exact" pour le retour simple
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement du fichier: {str(e)}")
            raise Exception(f"Erreur lors du traitement du fichier: {str(e)}")
    
    def save_to_excel(self, df, output_path):
        """Sauvegarder les résultats dans un fichier Excel"""
        try:
            df.to_excel(output_path, index=False)
            logger.info(f"Résultats sauvegardés dans: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde: {str(e)}")
            raise Exception(f"Erreur lors de la sauvegarde: {str(e)}")
    
    def generate_summary_report(self, input_file, matched, unmatched_total, output_file):
        """Générer un rapport de synthèse"""
        # Note: unmatched_total ici inclut les suggestions car process_excel_file retourne (matched, rest)
        # Idéalement on devrait passer les 3 compteurs. Pour l'instant on fait simple.
        
        total = matched + unmatched_total
        match_percentage = (matched / total * 100) if total > 0 else 0
        
        report = f"""
        RAPPORT DE CORRESPONDANCE
        =========================
        Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        Fichier d'entrée: {input_file}
        Fichier de sortie: {output_file}
        
        STATISTIQUES:
        -------------
        Total étudiants traités: {total}
        Correspondances exactes: {matched}
        Reste (Non trouvés ou Suggestions): {unmatched_total}
        
        NOUVEAU:
        --------
        Vérifiez la colonne 'STATUT' dans le fichier Excel.
        • 'TROUVE': Correspondance exacte sur le CODE.
        • 'SUGGESTION': Le code ne correspondait pas, mais le Nom/Prénom ressemble à un étudiant de la base (Score > 85%).
        • 'NON TROUVE': Aucune correspondance fiable.
        
        DÉTAILS:
        --------
        • Les étudiants trouvés ont leurs informations complètes de la base de données.
        • Pour les 'SUGGESTION', vérifiez visuellement si c'est la bonne personne.
        """
        
        return report