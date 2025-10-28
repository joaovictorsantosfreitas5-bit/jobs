# save_manager.py - VERSÃO ATUALIZADA COM SISTEMA DE CLASSES
import json
import os
import pygame
from utils import FONTE, TELA, LARGURA, ALTURA
from classes import SistemaClasses  # NOVA IMPORTACAO

class SaveManager:
    def __init__(self):
        self.saves_dir = "saves"
        self.max_profiles_per_user = 3

    def get_user_saves_dir(self, username):
        """Retorna o diretório de saves do usuário"""
        user_dir = os.path.join(self.saves_dir, username)
        if not os.path.exists(user_dir):
            os.makedirs(user_dir)
        return user_dir

    def criar_perfil(self, username, profile_name, player_data):
        """Cria um novo perfil para o usuário"""
        user_dir = self.get_user_saves_dir(username)
        
        # Verifica se já atingiu o limite de perfis
        profiles = self.listar_perfis(username)
        if len(profiles) >= self.max_profiles_per_user:
            return False, "Limite de perfis atingido (máximo 3)"
        
        # Verifica se o nome já existe
        profile_path = os.path.join(user_dir, f"{profile_name}.json")
        if os.path.exists(profile_path):
            return False, "Nome de perfil já existe"
        
        # Salva os dados
        try:
            with open(profile_path, 'w', encoding='utf-8') as f:
                json.dump(player_data, f, indent=2, ensure_ascii=False)
            return True, "Perfil criado com sucesso"
        except Exception as e:
            return False, f"Erro ao criar perfil: {str(e)}"

    def listar_perfis(self, username):
        """Lista todos os perfis do usuário"""
        user_dir = self.get_user_saves_dir(username)
        profiles = []
        
        if os.path.exists(user_dir):
            for file in os.listdir(user_dir):
                if file.endswith('.json'):
                    profile_name = file[:-5]  # Remove .json
                    profiles.append(profile_name)
        
        return sorted(profiles)

    def carregar_perfil(self, username, profile_name):
        """Carrega os dados de um perfil"""
        profile_path = os.path.join(self.saves_dir, username, f"{profile_name}.json")
        
        if not os.path.exists(profile_path):
            return None
        
        try:
            with open(profile_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Erro ao carregar perfil: {e}")
            return None

    def salvar_perfil(self, username, profile_name, player_data):
        """Salva os dados do perfil"""
        profile_path = os.path.join(self.saves_dir, username, f"{profile_name}.json")
        
        try:
            with open(profile_path, 'w', encoding='utf-8') as f:
                json.dump(player_data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Erro ao salvar perfil: {e}")
            return False

    def excluir_perfil(self, username, profile_name):
        """Exclui um perfil"""
        profile_path = os.path.join(self.saves_dir, username, f"{profile_name}.json")
        
        if os.path.exists(profile_path):
            try:
                os.remove(profile_path)
                return True, "Perfil excluído com sucesso"
            except Exception as e:
                return False, f"Erro ao excluir perfil: {str(e)}"
        else:
            return False, "Perfil não encontrado"

    def renomear_perfil(self, username, old_name, new_name):
        """Renomeia um perfil"""
        old_path = os.path.join(self.saves_dir, username, f"{old_name}.json")
        new_path = os.path.join(self.saves_dir, username, f"{new_name}.json")
        
        if not os.path.exists(old_path):
            return False, "Perfil original não encontrado"
        
        if os.path.exists(new_path):
            return False, "Já existe um perfil com este nome"
        
        try:
            os.rename(old_path, new_path)
            return True, "Perfil renomeado com sucesso"
        except Exception as e:
            return False, f"Erro ao renomear perfil: {str(e)}"

    def get_profile_info(self, username, profile_name):
        """Obtém informações básicas do perfil para exibição - MODIFICADO PARA INCLUIR CLASSE"""
        data = self.carregar_perfil(username, profile_name)
        if not data:
            return None
        
        # NOVO: Obtém atributos da classe para mostrar informações precisas
        classe = data.get('classe', 'Mercenário')
        atributos_classe = SistemaClasses.obter_atributos_classe(classe)
        
        return {
            'nome': profile_name,
            'nivel': data.get('nivel', 1),
            'vida': f"{data.get('vida', 0)}/{data.get('vida_max', atributos_classe['vida_base'])}",
            'experiencia': data.get('experiencia', 0),
            'moedas': data.get('moedas', 0),
            'inimigos_derrotados': data.get('inimigos_derrotados_total', 0),
            'inimigos_missao': data.get('inimigos_derrotados_missao', 0),
            'classe': classe,  # NOVO: Inclui classe
            'atributos_classe': atributos_classe  # NOVO: Atributos da classe
        }
