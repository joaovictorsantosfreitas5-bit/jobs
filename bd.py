# bd.py - MODIFICADO
import sqlite3
import json
import os

class BancoDeDados:
    def __init__(self, nome_banco="jogo.db"):
        self.conn = sqlite3.connect(nome_banco)
        self.cursor = self.conn.cursor()
        self.criar_tabelas()
        self._criar_diretorio_saves()

    def _criar_diretorio_saves(self):
        """Cria o diretório de saves se não existir"""
        if not os.path.exists("saves"):
            os.makedirs("saves")

    def criar_tabelas(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_usuario TEXT UNIQUE,
                senha TEXT,
                classe_personagem TEXT DEFAULT 'Mercenário'
            )
        ''')
        self.conn.commit()

    def criar_conta(self, nome, senha, classe="Mercenário"):
        try:
            self.cursor.execute("INSERT INTO usuarios (nome_usuario, senha, classe_personagem) VALUES (?, ?, ?)", 
                              (nome, senha, classe))
            self.conn.commit()
            
            # Cria diretório do usuário
            user_dir = os.path.join("saves", nome)
            if not os.path.exists(user_dir):
                os.makedirs(user_dir)
                
            return True
        except sqlite3.IntegrityError:
            return False

    def login(self, nome, senha):
        self.cursor.execute("SELECT * FROM usuarios WHERE nome_usuario=? AND senha=?", (nome, senha))
        return self.cursor.fetchone() is not None

    def usuario_existe(self, nome):
        self.cursor.execute("SELECT * FROM usuarios WHERE nome_usuario=?", (nome,))
        return self.cursor.fetchone() is not None

    def obter_classe_usuario(self, nome):
        """Obtém a classe do usuário"""
        self.cursor.execute("SELECT classe_personagem FROM usuarios WHERE nome_usuario=?", (nome,))
        resultado = self.cursor.fetchone()
        return resultado[0] if resultado else "Mercenário"
