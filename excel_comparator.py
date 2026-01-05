
import pandas as pd
from datetime import datetime
import re
from utils import logger

class ExcelComparator:
    def __init__(self):
        pass
    
    def normalize_code(self, code):
        """Normaliser les codes pour la comparaison"""
        if pd.isna(code):
            return ""
        
        code_str = str(code).strip()
        
        code_str = re.sub(r'\s+', '', code_str)
        return code_str
    
    def compare_excel_files(self, file1_path, file2_path, key_columns=['Code', 'Numéro']):
        """
        Compare deux fichiers Excel et génère un rapport
        
        Args:
            file1_path: Chemin du premier fichier (maquette)
            file2_path: Chemin du deuxième fichier (à comparer)
            key_columns: Liste des colonnes clés pour la correspondance
            
        Returns:
            tuple: (comparison_df, stats_dict, report_text)
        """
        try:
            logger.info(f"Début comparaison: {file1_path} vs {file2_path}")
            df1 = pd.read_excel(file1_path)
            df2 = pd.read_excel(file2_path)
            
            
            df1.columns = df1.columns.str.strip()
            df2.columns = df2.columns.str.strip()
            
            stats = {
                'file1_rows': len(df1),
                'file2_rows': len(df2),
                'matching_rows': 0,
                'only_in_file1': 0,
                'only_in_file2': 0
            }
            
         
            key_col1 = None
            key_col2 = None
            
            for col in key_columns:
                if col in df1.columns:
                    key_col1 = col
                if col in df2.columns:
                    key_col2 = col
            
            if not key_col1:
                key_col1 = df1.columns[0]
            if not key_col2:
                key_col2 = df2.columns[0]
            
            logger.info(f"Colonnes clés identifiées: {key_col1} (Fichier 1), {key_col2} (Fichier 2)")

            df1['code_normalized'] = df1[key_col1].apply(self.normalize_code)
            df2['code_normalized'] = df2[key_col2].apply(self.normalize_code)
            
            
            set1 = set(df1['code_normalized'])
            set2 = set(df2['code_normalized'])
            
           
            common_codes = set1 & set2
            only_in_file1 = set1 - set2
            only_in_file2 = set2 - set1
            
            stats['matching_rows'] = len(common_codes)
            stats['only_in_file1'] = len(only_in_file1)
            stats['only_in_file2'] = len(only_in_file2)
            
           
            comparison_data = []
            
            
            for code in sorted(common_codes):
                comparison_data.append({
                    'Code': code,
                    'Statut': 'CORRESPOND',
                    'Dans Fichier1': 'Oui',
                    'Dans Fichier2': 'Oui',
                    'Differences': 'Aucune'
                })
            
            # Pour les codes uniquement dans le fichier 1 li howa maquette
            for code in sorted(only_in_file1):
                comparison_data.append({
                    'Code': code,
                    'Statut': 'UNIQUEMENT FICHIER1',
                    'Dans Fichier1': 'Oui',
                    'Dans Fichier2': 'Non',
                    'Differences': 'N/A'
                })
            
            # Pour les codes uniquement dans le fichier 2
            for code in sorted(only_in_file2):
                comparison_data.append({
                    'Code': code,
                    'Statut': 'UNIQUEMENT FICHIER2',
                    'Dans Fichier1': 'Non',
                    'Dans Fichier2': 'Oui',
                    'Differences': 'N/A'
                })
            
          
            comparison_df = pd.DataFrame(comparison_data)
            
          
            report = self.generate_comparison_report(stats, file1_path, file2_path, key_col1)
            
            logger.info(f"Comparaison terminée. Matches: {stats['matching_rows']}")
            return comparison_df, stats, report
            
        except Exception as e:
            logger.error(f"Erreur lors de la comparaison: {str(e)}")
            raise Exception(f"Erreur lors de la comparaison: {str(e)}")
    
    def generate_comparison_report(self, stats, file1_path, file2_path, key_column):
        """Génère un rapport textuel de la comparaison"""
        
        report_lines = [
            "=" * 60,
            "RAPPORT DE COMPARISON EXCEL",
            "=" * 60,
            f"Date de génération: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Fichier 1: {file1_path}",
            f"Fichier 2: {file2_path}",
            f"Colonne clé utilisée: {key_column}",
            "-" * 60,
            "STATISTIQUES:",
            f"• Lignes dans Fichier 1: {stats['file1_rows']}",
            f"• Lignes dans Fichier 2: {stats['file2_rows']}",
            f"• Correspondances trouvées: {stats['matching_rows']}",
            f"• Uniquement dans Fichier 1: {stats['only_in_file1']}",
            f"• Uniquement dans Fichier 2: {stats['only_in_file2']}",
            "-" * 60,
        ]
        
        if stats['matching_rows'] > 0:
            match_percent1 = (stats['matching_rows'] / stats['file1_rows'] * 100) if stats['file1_rows'] > 0 else 0
            match_percent2 = (stats['matching_rows'] / stats['file2_rows'] * 100) if stats['file2_rows'] > 0 else 0
            
            report_lines.extend([
                "Taux de correspondance:",
                f"• Pour Fichier 1: {match_percent1:.2f}%",
                f"• Pour Fichier 2: {match_percent2:.2f}%",
                "-" * 60,
            ])
        
        return "\n".join(report_lines)
    
    def save_comparison_result(self, comparison_df, output_path):
        """Sauvegarde le résultat de la comparaison dans un fichier Excel"""
        try:
            
            comparison_df.to_excel(output_path, index=False)
            logger.info(f"Résultat de comparaison sauvegardé: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde: {str(e)}")
            raise Exception(f"Erreur lors de la sauvegarde: {str(e)}")