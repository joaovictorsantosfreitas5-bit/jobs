import pygame
import sys
import cv2
from utils import Botao, carregar_imagem, tocar_musica
from bd import BancoDeDados
from jogo import Jogo
from utils import LARGURA, ALTURA, FONTE, FONTE_TITULO, TELA, CLOCK, FPS

class Menu:

    def jogar(self):
        Jogo(tela=TELA).executar()  # passa a mesma tela do menu

    
    def __init__(self):
        self.db = BancoDeDados()
        self.cor_normal = (0, 0, 0, 0)
        self.cor_hover = (255, 255, 255, 40)
        largura_botao, altura_botao = 220, 60
        espacamento = 80
        total_altura = 4 * altura_botao + 3 * (espacamento - altura_botao)
        inicio_y = (ALTURA - total_altura) // 2
        centro_x = (LARGURA - largura_botao) // 2

        # Inicia música automaticamente
        tocar_musica()

        # Botões do menu
        self.botoes = [
            Botao("Jogar", centro_x, inicio_y, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.jogar),
            Botao("Opções", centro_x, inicio_y + espacamento, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.opcoes),
            Botao("Criar Conta", centro_x, inicio_y + espacamento * 2, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.criar_conta),
            Botao("Login", centro_x, inicio_y + espacamento * 3, largura_botao, altura_botao, self.cor_normal, self.cor_hover, self.login)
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
        y = 100  # posição vertical do título

        # Contorno do título
        for dx in range(-espessura_contorno, espessura_contorno + 1):
            for dy in range(-espessura_contorno, espessura_contorno + 1):
                if dx != 0 or dy != 0:
                    contorno = FONTE_TITULO.render(texto_titulo, True, cor_contorno)
                    TELA.blit(contorno, (x - contorno.get_width() // 2 + dx, y - contorno.get_height() // 2 + dy))

        # Texto principal
        titulo_principal = FONTE_TITULO.render(texto_titulo, True, cor_principal)
        TELA.blit(titulo_principal, (x - titulo_principal.get_width() // 2, y - titulo_principal.get_height() // 2))

        # Desenha os botões **depois** do título
        for botao in self.botoes:
            botao.desenhar(TELA)

    # ==========================
    # Ações dos botões
    # ==========================
    def jogar(self):
        Jogo().executar()

    def opcoes(self):
        self.mensagem_temporaria("Tela de opções em desenvolvimento", (255, 255, 0))

    def criar_conta(self):
        nome = self.caixa_texto("Digite o nome de usuário:")
        senha = self.caixa_texto("Digite a senha:", esconder_texto=True)
        if nome and senha:
            if self.db.criar_conta(nome, senha):
                self.mensagem_temporaria("Conta criada com sucesso!", (0, 255, 0))
            else:
                self.mensagem_temporaria("Usuário já existe!", (255, 0, 0))

    def login(self):
        nome = self.caixa_texto("Nome de usuário:")
        senha = self.caixa_texto("Senha:", esconder_texto=True)
        if nome and senha:
            if self.db.login(nome, senha):
                self.mensagem_temporaria("Login bem-sucedido!", (0, 255, 0))
            else:
                self.mensagem_temporaria("Usuário ou senha incorretos!", (255, 0, 0))

    # ==========================
    # Caixa de texto
    # ==========================
    def caixa_texto(self, mensagem, esconder_texto=False):
        texto = ""
        texto_visivel = ""  # Texto que será mostrado na tela
        ativo = True
        while ativo:
            TELA.fill((0, 0, 0))
            msg = FONTE.render(mensagem, True, (255, 255, 255))
            TELA.blit(msg, (LARGURA // 2 - msg.get_width() // 2, 200))
            
            # Decide o que mostrar: texto normal ou asteriscos
            if esconder_texto:
                texto_mostrar = "*" * len(texto)
            else:
                texto_mostrar = texto
                
            entrada = FONTE.render(texto_mostrar, True, (255, 255, 255))
            pygame.draw.rect(TELA, (100, 100, 100), (LARGURA // 2 - 200, 300, 400, 50), border_radius=8)
            TELA.blit(entrada, (LARGURA // 2 - entrada.get_width() // 2, 310))
            
            # Instrução para senha
            if esconder_texto:
                instrucao = FONTE.render("Senha será mostrada como asteriscos", True, (150, 150, 150))
                TELA.blit(instrucao, (LARGURA // 2 - instrucao.get_width() // 2, 360))
            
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
                    else:
                        texto += evento.unicode

    # ==========================
    # Mensagem temporária
    # ==========================
    def mensagem_temporaria(self, mensagem, cor):
        texto = FONTE.render(mensagem, True, cor)
        TELA.blit(texto, (LARGURA // 2 - texto.get_width() // 2, ALTURA - 150))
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

