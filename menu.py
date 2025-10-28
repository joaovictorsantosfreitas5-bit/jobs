# menu.py - MODIFICADO
import pygame
import cv2
import sys
import os
import shutil
import time
from utils import Botao, carregar_imagem, tocar_musica
from bd import BancoDeDados
from jogo import Jogo
from save_manager import SaveManager
from classes import SistemaClasses  # NOVA IMPORTACAO
from utils import LARGURA, ALTURA, FONTE, FONTE_TITULO, TELA, CLOCK, FPS

class Menu:
    def __init__(self):
        self.db = BancoDeDados()
        self.save_manager = SaveManager()
        self.cor_normal = (0, 0, 0, 0)
        self.cor_hover = (255, 255, 255, 40)
        largura_botao, altura_botao = 220, 60
        espacamento = 80
        total_altura = 6 * altura_botao + 5 * (espacamento - altura_botao)
        inicio_y = (ALTURA - total_altura) // 2
        centro_x = (LARGURA - largura_botao) // 2

        # Estado do usuário
        self.usuario_logado = None
        self.classe_selecionada = "Mercenário"  # NOVO: Classe padrão

        # Inicia música automaticamente
        tocar_musica()

        # Botões do menu
        self.botoes = [
            Botao("Jogar", centro_x, inicio_y, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.jogar),
            Botao("Opções", centro_x, inicio_y + espacamento, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.opcoes),
            Botao("Criar Conta", centro_x, inicio_y + espacamento * 2, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.criar_conta),
            Botao("Login", centro_x, inicio_y + espacamento * 3, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.login),
            Botao("Limpar Dados", centro_x, inicio_y + espacamento * 4, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.limpar_dados),
            Botao("Sair", centro_x, inicio_y + espacamento * 5, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.sair)
        ]

        # Vídeo de fundo
        self.video = cv2.VideoCapture("assets/fundo_video.mp4")

    def desenhar_video(self):
        ret, frame = self.video.read()
        if not ret:
            self.video.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.video.read()
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.resize(frame, (LARGURA, ALTURA))
        frame = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        TELA.blit(frame, (0, 0))

    def desenhar(self):
        # Fundo ou vídeo
        self.desenhar_video()

        # Título com contorno
        texto_titulo = "Clover of Darkness"
        cor_principal = (255, 255, 255)
        cor_contorno = (0, 0, 0)
        espessura_contorno = 5
        x = LARGURA // 2
        y = 100

        # Contorno do título
        for dx in range(-espessura_contorno, espessura_contorno + 1):
            for dy in range(-espessura_contorno, espessura_contorno + 1):
                if dx != 0 or dy != 0:
                    contorno = FONTE_TITULO.render(texto_titulo, True, cor_contorno)
                    TELA.blit(contorno, (x - contorno.get_width() // 2 + dx, y - contorno.get_height() // 2 + dy))

        # Texto principal
        titulo_principal = FONTE_TITULO.render(texto_titulo, True, cor_principal)
        TELA.blit(titulo_principal, (x - titulo_principal.get_width() // 2, y - titulo_principal.get_height() // 2))

        # Desenha os botões
        for botao in self.botoes:
            botao.desenhar(TELA)

        # Mostra usuário logado se estiver logado
        if self.usuario_logado:
            user_text = FONTE.render(f"Logado como: {self.usuario_logado}", True, (200, 255, 200))
            TELA.blit(user_text, (20, ALTURA - 40))
            
            # NOVO: Mostra classe do personagem se disponível
            try:
                classe = self.db.obter_classe_usuario(self.usuario_logado)
                classe_text = FONTE.render(f"Classe: {classe}", True, (200, 200, 255))
                TELA.blit(classe_text, (20, ALTURA - 80))
            except:
                pass

        # Versão do jogo
        versao_texto = FONTE.render("v1.0 - Sistema de Classes", True, (150, 150, 150))  # MODIFICADO
        TELA.blit(versao_texto, (LARGURA - versao_texto.get_width() - 20, ALTURA - 40))

    # ==========================
    # Ações dos botões
    # ==========================
    def jogar(self):
        if not self.usuario_logado:
            self.mensagem_temporaria("Faça login primeiro!", (255, 255, 0))
            return
        
        perfis = self.save_manager.listar_perfis(self.usuario_logado)
        
        if not perfis:
            self.criar_primeiro_perfil()
        else:
            self.selecionar_perfil()

    def opcoes(self):
        self.mensagem_temporaria("Tela de opções em desenvolvimento", (255, 255, 0))

    def criar_conta(self):
        # NOVO: Primeiro seleciona a classe
        classe_selecionada = self.selecionar_classe()
        if classe_selecionada is None:
            return
            
        nome = self.caixa_texto("Digite o nome de usuário:", max_caracteres=25)
        if nome is None:
            return
            
        senha = self.caixa_texto("Digite a senha:", esconder_texto=True, max_caracteres=20)
        if senha is None:
            return
            
        if nome and senha:
            # MODIFICADO: Passa a classe selecionada
            if self.db.criar_conta(nome, senha, classe_selecionada):
                self.mensagem_temporaria("Conta criada com sucesso!", (0, 255, 0))
            else:
                self.mensagem_temporaria("Usuário já existe!", (255, 0, 0))

    def login(self):
        nome = self.caixa_texto("Nome de usuário:", max_caracteres=25)
        if nome is None:
            return
            
        senha = self.caixa_texto("Senha:", esconder_texto=True, max_caracteres=20)
        if senha is None:
            return
            
        if nome and senha:
            if self.db.login(nome, senha):
                self.usuario_logado = nome
                # NOVO: Obtém a classe do usuário
                self.classe_selecionada = self.db.obter_classe_usuario(nome)
                self.mensagem_temporaria("Login bem-sucedido!", (0, 255, 0))
            else:
                self.mensagem_temporaria("Usuário ou senha incorretos!", (255, 0, 0))

    def limpar_dados(self):
        """Limpa todos os dados do jogo - VERSÃO SIMPLIFICADA E SEGURA"""
        if not self.caixa_confirmacao("ATENÇÃO: Isso apagará TODOS os dados do jogo!\nContas, perfis e progresso serão perdidos.\n\nDeseja continuar?"):
            return
        
        try:
            # Fecha a conexão com o banco de dados primeiro
            if hasattr(self.db, 'conn'):
                self.db.conn.close()
            
            apagados = []
            
            # Método SIMPLIFICADO para apagar pasta de saves
            if os.path.exists("saves"):
                try:
                    import shutil
                    shutil.rmtree("saves")
                    apagados.append("saves")
                    print("✅ Pasta 'saves' apagada com sucesso")
                except Exception as e:
                    print(f"❌ Erro ao apagar pasta saves: {e}")
                    # Tenta método alternativo: apagar arquivos dentro da pasta
                    try:
                        for root, dirs, files in os.walk("saves", topdown=False):
                            for file in files:
                                try:
                                    os.remove(os.path.join(root, file))
                                except:
                                    pass
                            for dir in dirs:
                                try:
                                    os.rmdir(os.path.join(root, dir))
                                except:
                                    pass
                        apagados.append("saves (parcialmente)")
                    except:
                        self.mensagem_temporaria("Não foi possível apagar completamente a pasta de saves", (255, 165, 0))
            
            # Método SIMPLIFICADO para apagar banco de dados
            if os.path.exists("jogo.db"):
                try:
                    os.remove("jogo.db")
                    apagados.append("banco de dados")
                    print("✅ Banco de dados apagado com sucesso")
                except Exception as e:
                    print(f"❌ Erro ao apagar banco de dados: {e}")
                    self.mensagem_temporaria("Não foi possível apagar o banco de dados", (255, 165, 0))
            
            # Recria o banco de dados
            self.db = BancoDeDados()
            
            # Reseta estado
            self.usuario_logado = None
            self.classe_selecionada = "Mercenário"  # NOVO: Reseta classe
            
            if apagados:
                self.mensagem_temporaria("Dados apagados com sucesso!", (0, 255, 0))
            else:
                self.mensagem_temporaria("Nenhum dado encontrado para apagar.", (255, 255, 0))
            
        except Exception as e:
            print(f"❌ Erro geral em limpar_dados: {e}")
            self.mensagem_temporaria(f"Erro: {str(e)}", (255, 0, 0))

    def sair(self):
        if self.caixa_confirmacao("Deseja realmente sair do jogo?"):
            pygame.quit()
            sys.exit()

    # ==========================
    # NOVO: Sistema de Seleção de Classe
    # ==========================
    def selecionar_classe(self):
        """Interface para seleção de classe"""
        classes = SistemaClasses.listar_classes()
        classe_selecionada = "Mercenário"
        largura, altura = 700, 500
        x = (LARGURA - largura) // 2
        y = (ALTURA - altura) // 2
        
        botoes_classes = []
        for i, classe in enumerate(classes):
            linha = i // 2
            coluna = i % 2
            btn_x = x + 50 + coluna * 300
            btn_y = y + 100 + linha * 120
            botoes_classes.append({
                'rect': pygame.Rect(btn_x, btn_y, 250, 100),
                'classe': classe,
                'atributos': SistemaClasses.obter_atributos_classe(classe)
            })
        
        btn_confirmar_rect = pygame.Rect(x + largura - 200, y + altura - 60, 150, 50)
        btn_cancelar_rect = pygame.Rect(x + 50, y + altura - 60, 150, 50)
        
        while True:
            self.desenhar_video()
            
            # Caixa de seleção de classe
            caixa = pygame.Surface((largura, altura), pygame.SRCALPHA)
            caixa.fill((20, 20, 30, 230))
            pygame.draw.rect(caixa, (200, 200, 200), caixa.get_rect(), 2)
            TELA.blit(caixa, (x, y))
            
            # Título
            titulo = FONTE_TITULO.render("Selecione sua Classe", True, (255, 255, 255))
            TELA.blit(titulo, (x + (largura - titulo.get_width()) // 2, y + 20))
            
            # Desenha classes
            for botao in botoes_classes:
                cor_fundo = SistemaClasses.obter_cor_classe(botao['classe'])
                if botao['classe'] == classe_selecionada:
                    # Destacar classe selecionada
                    pygame.draw.rect(TELA, (255, 255, 255), botao['rect'], 4, border_radius=12)
                    pygame.draw.rect(TELA, cor_fundo, botao['rect'], border_radius=10)
                else:
                    pygame.draw.rect(TELA, cor_fundo, botao['rect'], border_radius=10)
                
                if botao['rect'].collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(TELA, (255, 255, 255, 100), botao['rect'], border_radius=10)
                
                # Nome da classe
                nome_text = FONTE.render(botao['classe'], True, (255, 255, 255))
                TELA.blit(nome_text, (botao['rect'].centerx - nome_text.get_width() // 2, botao['rect'].y + 10))
                
                # Atributos
                fonte_pequena = pygame.font.Font(None, 18)
                atributos = [
                    f"Vida: {botao['atributos']['vida_base']}",
                    f"Dano: {botao['atributos']['dano_base']}",
                    f"Defesa: {botao['atributos']['defesa_base']}",
                    f"Velocidade: {botao['atributos']['velocidade_base']}"
                ]
                
                for j, atributo in enumerate(atributos):
                    attr_text = fonte_pequena.render(atributo, True, (200, 200, 200))
                    TELA.blit(attr_text, (botao['rect'].x + 10, botao['rect'].y + 35 + j * 15))
                
                # Descrição
                desc_text = fonte_pequena.render(botao['atributos']['descricao'], True, (180, 180, 180))
                TELA.blit(desc_text, (botao['rect'].centerx - desc_text.get_width() // 2, botao['rect'].y + 80))
            
            # Botão Confirmar
            cor_confirmar = (60, 180, 60) if classe_selecionada else (100, 100, 100)
            pygame.draw.rect(TELA, cor_confirmar, btn_confirmar_rect, border_radius=8)
            pygame.draw.rect(TELA, (200, 200, 200), btn_confirmar_rect, 2, border_radius=8)
            confirmar_text = FONTE.render("Confirmar", True, (255, 255, 255))
            TELA.blit(confirmar_text, (btn_confirmar_rect.centerx - confirmar_text.get_width() // 2, 
                                     btn_confirmar_rect.centery - confirmar_text.get_height() // 2))
            
            # Botão Cancelar
            pygame.draw.rect(TELA, (180, 60, 60), btn_cancelar_rect, border_radius=8)
            pygame.draw.rect(TELA, (200, 200, 200), btn_cancelar_rect, 2, border_radius=8)
            cancelar_text = FONTE.render("Cancelar", True, (255, 255, 255))
            TELA.blit(cancelar_text, (btn_cancelar_rect.centerx - cancelar_text.get_width() // 2, 
                                    btn_cancelar_rect.centery - cancelar_text.get_height() // 2))
            
            pygame.display.flip()
            
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        return None
                    elif evento.key == pygame.K_RETURN and classe_selecionada:
                        return classe_selecionada
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    for botao in botoes_classes:
                        if botao['rect'].collidepoint(evento.pos):
                            classe_selecionada = botao['classe']
                    
                    if btn_confirmar_rect.collidepoint(evento.pos) and classe_selecionada:
                        return classe_selecionada
                    
                    if btn_cancelar_rect.collidepoint(evento.pos):
                        return None
            
            CLOCK.tick(FPS)

    # ==========================
    # Sistema de Perfis (MODIFICADO para incluir classe)
    # ==========================
    def criar_primeiro_perfil(self):
        nome_perfil = "Aventureiro"
        
        player_data = {
            'nivel': 1,
            'vida': 100,
            'vida_max': 100,
            'experiencia': 0,
            'moedas': 0,
            'inimigos_derrotados': 0,
            'posicao': {'x': LARGURA//2, 'y': ALTURA//2},
            'inventario': [],
            'equipamento': {'arma': None, 'armadura': None},
            'classe': self.classe_selecionada  # NOVO: Inclui classe nos dados
        }
        
        success, message = self.save_manager.criar_perfil(self.usuario_logado, nome_perfil, player_data)
        
        if success:
            self.mensagem_temporaria(f"Perfil '{nome_perfil}' criado! Iniciando jogo...", (0, 255, 0))
            self.iniciar_jogo(nome_perfil)
        else:
            self.mensagem_temporaria(message, (255, 0, 0))

    def selecionar_perfil(self):
        perfis = self.save_manager.listar_perfis(self.usuario_logado)
        
        if len(perfis) == 1:
            self.iniciar_jogo(perfis[0])
        else:
            perfil_selecionado = self.caixa_selecao_perfis(perfis)
            if perfil_selecionado:
                self.iniciar_jogo(perfil_selecionado)

    def caixa_selecao_perfis(self, perfis):
        selecionado = None
        largura, altura = 500, 200 + len(perfis) * 60
        x = (LARGURA - largura) // 2
        y = (ALTURA - altura) // 2
        
        botoes_perfis = []
        for i, perfil in enumerate(perfis):
            btn_y = y + 80 + i * 60
            info = self.save_manager.get_profile_info(self.usuario_logado, perfil)
            
            botoes_perfis.append({
                'rect': pygame.Rect(x + 50, btn_y, largura - 100, 50),
                'perfil': perfil,
                'info': info
            })
        
        btn_novo_rect = pygame.Rect(x + 50, y + 80 + len(perfis) * 60, largura - 100, 50)
        btn_excluir_todos_rect = pygame.Rect(x + 50, y + 80 + (len(perfis) + 1) * 60, largura - 100, 40)
        
        while selecionado is None:
            self.desenhar_video()
            
            caixa = pygame.Surface((largura, altura + 100), pygame.SRCALPHA)
            caixa.fill((20, 20, 30, 230))
            pygame.draw.rect(caixa, (200, 200, 200), caixa.get_rect(), 2)
            TELA.blit(caixa, (x, y))
            
            titulo = FONTE.render("Selecione um Perfil", True, (255, 255, 255))
            TELA.blit(titulo, (x + (largura - titulo.get_width()) // 2, y + 20))
            
            # Desenha perfis
            for i, botao in enumerate(botoes_perfis):
                cor_fundo = (60, 60, 80, 200) if botao['rect'].collidepoint(pygame.mouse.get_pos()) else (40, 40, 60, 200)
                pygame.draw.rect(TELA, cor_fundo, botao['rect'], border_radius=8)
                pygame.draw.rect(TELA, (200, 200, 200), botao['rect'], 2, border_radius=8)
                
                if botao['info']:
                    nome_text = FONTE.render(botao['perfil'], True, (255, 255, 255))
                    nivel_text = FONTE.render(f"Nível {botao['info']['nivel']}", True, (200, 200, 100))
                    vida_text = FONTE.render(f"Vida: {botao['info']['vida']}", True, (100, 255, 100))
                    # NOVO: Mostra classe do perfil
                    classe_text = FONTE.render(f"Classe: {botao['info'].get('classe', 'Mercenário')}", True, (150, 150, 255))
                    
                    TELA.blit(nome_text, (botao['rect'].x + 10, botao['rect'].y + 5))
                    TELA.blit(nivel_text, (botao['rect'].x + 10, botao['rect'].y + 25))
                    TELA.blit(vida_text, (botao['rect'].x + 150, botao['rect'].y + 25))
                    TELA.blit(classe_text, (botao['rect'].x + 280, botao['rect'].y + 25))
            
            # Botão Novo Perfil
            cor_novo = (60, 80, 60, 200) if btn_novo_rect.collidepoint(pygame.mouse.get_pos()) else (40, 60, 40, 200)
            pygame.draw.rect(TELA, cor_novo, btn_novo_rect, border_radius=8)
            pygame.draw.rect(TELA, (200, 200, 200), btn_novo_rect, 2, border_radius=8)
            
            novo_text = FONTE.render("+ Criar Novo Perfil", True, (100, 255, 100))
            TELA.blit(novo_text, (btn_novo_rect.centerx - novo_text.get_width()//2, btn_novo_rect.centery - novo_text.get_height()//2))
            
            # Botão Excluir Todos
            cor_excluir = (80, 60, 60, 200) if btn_excluir_todos_rect.collidepoint(pygame.mouse.get_pos()) else (60, 40, 40, 200)
            pygame.draw.rect(TELA, cor_excluir, btn_excluir_todos_rect, border_radius=6)
            pygame.draw.rect(TELA, (200, 150, 150), btn_excluir_todos_rect, 2, border_radius=6)
            
            excluir_text = FONTE.render("🗑️ Excluir Todos os Perfis", True, (255, 150, 150))
            TELA.blit(excluir_text, (btn_excluir_todos_rect.centerx - excluir_text.get_width()//2, btn_excluir_todos_rect.centery - excluir_text.get_height()//2))
            
            pygame.display.flip()
            
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        return None
                    for i in range(min(len(perfis), 9)):
                        if evento.key == getattr(pygame, f'K_{i+1}'):
                            return perfis[i]
                
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    for botao in botoes_perfis:
                        if botao['rect'].collidepoint(evento.pos):
                            return botao['perfil']
                    
                    if btn_novo_rect.collidepoint(evento.pos):
                        self.criar_novo_perfil()
                        return None
                    
                    if btn_excluir_todos_rect.collidepoint(evento.pos):
                        self.excluir_todos_perfis()
                        return None
            
            CLOCK.tick(FPS)
        
        return selecionado

    def excluir_todos_perfis(self):
        """Exclui todos os perfis do usuário atual - VERSÃO SIMPLIFICADA"""
        if not self.usuario_logado:
            self.mensagem_temporaria("Nenhum usuário logado!", (255, 0, 0))
            return
        
        perfis = self.save_manager.listar_perfis(self.usuario_logado)
        if not perfis:
            self.mensagem_temporaria("Nenhum perfil para excluir!", (255, 255, 0))
            return
        
        if not self.caixa_confirmacao(f"Excluir TODOS os {len(perfis)} perfis?"):
            return
        
        try:
            user_dir = os.path.join("saves", self.usuario_logado)
            if os.path.exists(user_dir):
                try:
                    import shutil
                    shutil.rmtree(user_dir)
                    self.mensagem_temporaria(f"Todos os {len(perfis)} perfis excluídos!", (0, 255, 0))
                except Exception as e:
                    print(f"❌ Erro ao excluir perfis: {e}")
                    self.mensagem_temporaria("Não foi possível excluir os perfis", (255, 0, 0))
            else:
                self.mensagem_temporaria("Pasta do usuário não encontrada!", (255, 0, 0))
                
        except Exception as e:
            print(f"❌ Erro em excluir_todos_perfis: {e}")
            self.mensagem_temporaria(f"Erro: {str(e)}", (255, 0, 0))

    def criar_novo_perfil(self):
        if len(self.save_manager.listar_perfis(self.usuario_logado)) >= 3:
            self.mensagem_temporaria("Limite de 3 perfis atingido!", (255, 0, 0))
            return
        
        nome_perfil = self.caixa_texto("Nome do novo perfil:", max_caracteres=20)
        if not nome_perfil:
            return
        
        player_data = {
            'nivel': 1,
            'vida': 100,
            'vida_max': 100,
            'experiencia': 0,
            'moedas': 0,
            'inimigos_derrotados': 0,
            'posicao': {'x': LARGURA//2, 'y': ALTURA//2},
            'inventario': [],
            'equipamento': {'arma': None, 'armadura': None},
            'classe': self.classe_selecionada  # NOVO: Inclui classe nos dados
        }
        
        success, message = self.save_manager.criar_perfil(self.usuario_logado, nome_perfil, player_data)
        self.mensagem_temporaria(message, (0, 255, 0) if success else (255, 0, 0))
        
        if success:
            self.iniciar_jogo(nome_perfil)

    def iniciar_jogo(self, nome_perfil):
        self.mensagem_temporaria(f"Carregando perfil '{nome_perfil}'...", (0, 255, 255))
        
        player_data = self.save_manager.carregar_perfil(self.usuario_logado, nome_perfil)
        if player_data:
            jogo = Jogo(self.usuario_logado, nome_perfil, self.save_manager, player_data)
            jogo.executar()
        else:
            self.mensagem_temporaria("Erro ao carregar perfil!", (255, 0, 0))

    # ==========================
    # Utilitários (mantidos iguais)
    # ==========================
    def caixa_texto(self, mensagem, esconder_texto=False, max_caracteres=50):
        texto = ""
        ativo = True
        caixa_largura = 400
        caixa_altura = 50
        
        while ativo:
            TELA.fill((0, 0, 0))
            self.desenhar_video()
            
            msg = FONTE.render(mensagem, True, (255, 255, 255))
            TELA.blit(msg, (LARGURA // 2 - msg.get_width() // 2, 200))
            
            if esconder_texto:
                texto_mostrar = "*" * len(texto)
            else:
                texto_mostrar = texto
                
            entrada = FONTE.render(texto_mostrar, True, (255, 255, 255))
            
            texto_largura = entrada.get_width()
            if texto_largura > caixa_largura - 20:
                temp_texto = texto_mostrar
                while FONTE.render(temp_texto, True, (255, 255, 255)).get_width() > caixa_largura - 20 and len(temp_texto) > 1:
                    temp_texto = temp_texto[1:]
                texto_visivel = temp_texto
                entrada = FONTE.render(texto_visivel, True, (255, 255, 255))
            else:
                texto_visivel = texto_mostrar
                
            caixa_x = LARGURA // 2 - caixa_largura // 2
            caixa_y = 300
            pygame.draw.rect(TELA, (100, 100, 100), (caixa_x, caixa_y, caixa_largura, caixa_altura), border_radius=8)
            pygame.draw.rect(TELA, (200, 200, 200), (caixa_x, caixa_y, caixa_largura, caixa_altura), 2, border_radius=8)
            
            texto_y = caixa_y + (caixa_altura - entrada.get_height()) // 2
            TELA.blit(entrada, (caixa_x + 10, texto_y))
            
            contador = FONTE.render(f"{len(texto)}/{max_caracteres}", True, (150, 150, 150))
            TELA.blit(contador, (caixa_x + caixa_largura - contador.get_width() - 10, caixa_y + caixa_altura + 5))
            
            if esconder_texto:
                instrucao = FONTE.render("Senha será mostrada como asteriscos", True, (150, 150, 150))
                TELA.blit(instrucao, (LARGURA // 2 - instrucao.get_width() // 2, 360))
            
            instrucoes = FONTE.render("Enter: Confirmar | ESC: Cancelar | Backspace: Apagar", True, (180, 180, 180))
            TELA.blit(instrucoes, (LARGURA // 2 - instrucoes.get_width() // 2, 400))
            
            pygame.display.flip()
            
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_RETURN:
                        return texto
                    elif evento.key == pygame.K_BACKSPACE:
                        texto = texto[:-1]
                    elif evento.key == pygame.K_ESCAPE:
                        return None
                    elif len(texto) < max_caracteres:
                        if evento.unicode.isprintable():
                            texto += evento.unicode
        return texto

    def caixa_confirmacao(self, mensagem):
        confirmado = None
        largura, altura = 500, 200
        x = (LARGURA - largura) // 2
        y = (ALTURA - altura) // 2
        
        linhas = mensagem.split('\n')
        
        botao_sim = Botao("Sim", x + 50, y + 120, 120, 50, self.cor_normal, self.cor_hover, lambda: True)
        botao_nao = Botao("Não", x + 330, y + 120, 120, 50, self.cor_normal, self.cor_hover, lambda: False)
        
        while confirmado is None:
            self.desenhar_video()
            
            caixa = pygame.Surface((largura, altura), pygame.SRCALPHA)
            caixa.fill((20, 20, 30, 230))
            pygame.draw.rect(caixa, (200, 200, 200), caixa.get_rect(), 2)
            TELA.blit(caixa, (x, y))
            
            for i, linha in enumerate(linhas):
                msg = FONTE.render(linha, True, (255, 255, 255))
                TELA.blit(msg, (x + (largura - msg.get_width()) // 2, y + 30 + i * 25))
            
            botao_sim.desenhar(TELA)
            botao_nao.desenhar(TELA)
            
            pygame.display.flip()
            
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        return False
                    elif evento.key == pygame.K_y or evento.key == pygame.K_RETURN:
                        return True
                    elif evento.key == pygame.K_n:
                        return False
                
                if evento.type == pygame.MOUSEBUTTONDOWN:
                    if botao_sim.rect.collidepoint(evento.pos):
                        return True
                    elif botao_nao.rect.collidepoint(evento.pos):
                        return False
            
            CLOCK.tick(FPS)
        
        return confirmado

    def mensagem_temporaria(self, mensagem, cor):
        texto = FONTE.render(mensagem, True, cor)
        
        bg_width = texto.get_width() + 40
        bg_height = texto.get_height() + 20
        bg_x = LARGURA // 2 - bg_width // 2
        bg_y = ALTURA - 180
        
        bg_surface = pygame.Surface((bg_width, bg_height), pygame.SRCALPHA)
        bg_surface.fill((0, 0, 0, 180))
        pygame.draw.rect(bg_surface, (255, 255, 255), bg_surface.get_rect(), 2)
        
        TELA.blit(bg_surface, (bg_x, bg_y))
        TELA.blit(texto, (LARGURA // 2 - texto.get_width() // 2, ALTURA - 170))
        
        pygame.display.flip()
        pygame.time.delay(1500)

    # ==========================
    # Loop principal
    # ==========================
    def executar(self):
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                for botao in self.botoes:
                    botao.clicar(evento)
            
            self.desenhar()
            pygame.display.flip()
            CLOCK.tick(FPS)
