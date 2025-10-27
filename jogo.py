import pygame, sys, random
from utils import *
import jogador
import npc
import inimigo
from utils import atualizar_particulas

class Jogo:
    def __init__(self, tela=None):
        # usa a tela passada ou cria uma nova
        self.tela = tela if tela else pygame.display.set_mode((LARGURA, ALTURA))
        
        # Spawn fixo do jogador
        spawn_x = LARGURA // 2
        spawn_y = ALTURA // 2
        self.jogador = Jogador(spawn_x, spawn_y)

        # NPCs com missão de exemplo
        missao_exemplo = {"objetivo": 3, "recompensa_xp": 40, "recompensa_moedas": 25}
        self.npcs = [
            NPC(300, 300, ["Olá aventureiro!", "Derrote 3 inimigos para mim."],
                missao=missao_exemplo, opcoes=["Aceitar missão", "Recusar", "Pedir dica"])
        ]

        # Inimigos posicionados manualmente
        self.inimigos = [
            Inimigo(600, 300),
            Inimigo(700, 400),
            Inimigo(500, 500)
        ]

        # Fundo do feudo (pixelado)
        self.fundo = pygame.image.load("assets/fundo_feudo_pixel.png").convert_alpha()
        self.fundo = pygame.transform.scale(self.fundo, (LARGURA, ALTURA))

        self.ativo = True
        self.entrada_ataque = False

    def executar(self):
        while self.ativo:
            # ---------- Eventos ----------
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        self.ativo = False
                    elif evento.key == pygame.K_SPACE:
                        for npc in self.npcs:
                            if npc.dialogo_ativo:
                                npc.avancar_dialogo()
                    elif evento.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        for npc in self.npcs:
                            if npc.dialogo_ativo:
                                npc.escolher_opcao(evento.key, self.jogador)
                    # Controle do inventário
                    elif self.jogador.handle_inventario_key(evento.key):
                        pass
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    # Clicou no inventário?
                    if self.jogador.handle_inventario_click(evento.pos):
                        continue
                    # Ataque corpo-a-corpo
                    if evento.button == 1:
                        self.jogador.iniciar_ataque()

            # ---------- Movimentação ----------
            teclas = pygame.key.get_pressed()
            self.jogador.mover(teclas)

            for inimigo in self.inimigos:
                inimigo.mover(self.jogador)
                inimigo.atacar(self.jogador)

            # Aplica dano no momento certo do ataque
            if self.jogador.atacando:
                self.jogador.aplicar_ataque(self.inimigos)

            # Verifica missões dos NPCs
            for npc in self.npcs:
                npc.verificar_missao(self.jogador)

            # ---------- Desenho ----------
            self.tela.blit(self.fundo, (0, 0))  # desenha o fundo

            # Jogador
            self.jogador.desenhar(self.tela)

            # NPCs
            for npc in self.npcs:
                npc.desenhar(self.tela)
                npc.interagir(self.jogador, teclas)
                npc.desenhar_dialogo(self.tela)

            # Inimigos
            for inimigo in self.inimigos:
                inimigo.desenhar(self.tela)

            # HUD do jogador
            self.jogador.desenhar_hud(self.tela)

            # Inventário por último
            self.jogador.desenhar_inventario(self.tela)

            # Partículas
            atualizar_particulas(self.tela)

            # Atualiza tela
            pygame.display.flip()
            CLOCK.tick(FPS)
