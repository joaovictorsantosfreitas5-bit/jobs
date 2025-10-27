import random
import pygame
from utils import *
from utils import carregar_spritesheet, criar_particulas

class Inimigo:
    def __init__(self, x, y, imagem_path="assets/inimigo_sprites.png"):
        # ------------------------
        # Sprites e animações - CORREÇÃO: com fallback
        # ------------------------
        try:
            self.imagem = carregar_imagem("assets/inimigo.png", 50, 50)
        except:
            # Fallback: criar imagem básica
            self.imagem = pygame.Surface((50, 50), pygame.SRCALPHA)
            pygame.draw.rect(self.imagem, (200, 0, 0), (0, 0, 50, 50))  # Vermelho
            pygame.draw.circle(self.imagem, (100, 0, 0), (25, 25), 20)
        
        self.rect = pygame.Rect(x, y, 50, 50)
        
        # ------------------------
        # Atributos de combate
        # ------------------------
        self.vida_max = 100
        self.vida = self.vida_max
        self.velocidade = 1.6
        self.ativo = True
        self.cor_tempo = 0

        # ------------------------
        # IA simples
        # ------------------------
        self.estado = "patrulha"
        self.visao = 220
        self.direcao_patrulha = [random.choice([-1, 1]), random.choice([-1, 1])]
        self.tempo_patrulha = 0

        # ------------------------
        # Combate
        # ------------------------
        self.dano = 5
        self.cooldown_ataque = 0
        self.tempo_entre_ataques = 40

        # ------------------------
        # Recompensas
        # ------------------------
        self.xp_drop = 10

    # ------------------------
    # Movimento - CORREÇÃO: lógica melhorada
    # ------------------------
    def mover(self, jogador):
        if not self.ativo:
            return
            
        dx = jogador.rect.centerx - self.rect.centerx
        dy = jogador.rect.centery - self.rect.centery
        distancia = (dx**2 + dy**2)**0.5
        
        # CORREÇÃO: Perseguição mais suave
        if distancia <= self.visao and distancia > 45:
            # Normaliza a direção e persegue
            if distancia > 0:  # Evita divisão por zero
                dx_normalized = dx / distancia
                dy_normalized = dy / distancia
                self.rect.x += self.velocidade * dx_normalized
                self.rect.y += self.velocidade * dy_normalized
                self.estado = "perseguindo"
        elif distancia <= 45:
            # Ataque - ficar parado
            self.estado = "atacando"
        else:
            # Patrulha aleatória melhorada
            self.estado = "patrulha"
            self.tempo_patrulha += 1
            
            # Muda direção periodicamente
            if self.tempo_patrulha >= 60:  # A cada ~1 segundo
                self.direcao_patrulha = [random.choice([-1, 0, 1]), random.choice([-1, 0, 1])]
                self.tempo_patrulha = 0
            
            self.rect.x += self.direcao_patrulha[0] * self.velocidade * 0.7
            self.rect.y += self.direcao_patrulha[1] * self.velocidade * 0.7

        # CORREÇÃO: Limita movimento dentro da tela de forma segura
        try:
            tela_rect = pygame.display.get_surface().get_rect()
            self.rect.clamp_ip(tela_rect)
        except:
            # Fallback se não conseguir acessar a tela
            self.rect.x = max(0, min(self.rect.x, 800 - self.rect.width))
            self.rect.y = max(0, min(self.rect.y, 600 - self.rect.height))
        
        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

    # ------------------------
    # Ataque - CORREÇÃO: verificação melhorada
    # ------------------------
    def atacar(self, jogador):
        if not self.ativo or self.cooldown_ataque > 0:
            return
            
        # CORREÇÃO: Verifica colisão e se jogador está vivo
        if (self.rect.colliderect(jogador.rect) and 
            hasattr(jogador, 'receber_dano') and 
            hasattr(jogador, 'vida') and 
            jogador.vida > 0):
            
            # Aplica dano
            jogador.receber_dano(self.dano)
            self.cooldown_ataque = self.tempo_entre_ataques
            
            # Efeito visual
            criar_particulas(jogador.rect.centerx, jogador.rect.centery, 
                           quantidade=5, cor=(255, 0, 0))

    # ------------------------
    # Receber Dano - CORREÇÃO: lógica mais robusta
    # ------------------------
    def receber_dano(self, valor, jogador):
        if not self.ativo:
            return False
            
        self.vida -= valor
        self.cor_tempo = 8  # Tempo do efeito visual
        
        # CORREÇÃO: Verifica morte
        if self.vida <= 0:
            self.ativo = False
            
            # CORREÇÃO: Recompensas com verificações seguras
            if hasattr(jogador, 'inimigos_derrotados'):
                jogador.inimigos_derrotados += 1
                
            if hasattr(jogador, 'add_xp'):
                jogador.add_xp(self.xp_drop)
            elif hasattr(jogador, 'ganhar_experiencia'):
                jogador.ganhar_experiencia(self.xp_drop)
            elif hasattr(jogador, 'experiencia'):
                jogador.experiencia += self.xp_drop
                
            if hasattr(jogador, 'moedas'):
                jogador.moedas += random.randint(1, 6)
                
            # Efeito de morte
            criar_particulas(self.rect.centerx, self.rect.centery, quantidade=12)
            return True  # Indica que o inimigo morreu
            
        return False  # Ainda vivo

    # ------------------------
    # Desenho - CORREÇÃO: efeitos visuais melhorados
    # ------------------------
    def desenhar(self, tela):
        if not self.ativo:
            return
        
        # CORREÇÃO: Efeito de dano mais visível
        if self.cor_tempo > 0:
            # Desenha inimigo normal
            tela.blit(self.imagem, self.rect)
            
            # Overlay vermelho piscante
            if self.cor_tempo % 2 == 0:  # Pisca
                overlay = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
                overlay.fill((255, 0, 0, 120))  # Vermelho semi-transparente
                tela.blit(overlay, self.rect)
                
            self.cor_tempo -= 1
        else:
            # Desenha inimigo normal
            tela.blit(self.imagem, self.rect)

        # CORREÇÃO: Barra de vida mais informativa
        self._desenhar_barra_vida(tela)

    def _desenhar_barra_vida(self, tela):
        """Desenha a barra de vida do inimigo"""
        largura_barra = self.rect.width
        altura_barra = 6
        x = self.rect.x
        y = self.rect.y - 10
        
        # Fundo da barra
        pygame.draw.rect(tela, (80, 0, 0), (x, y, largura_barra, altura_barra))
        
        # Vida atual
        if self.vida_max > 0:
            vida_width = int(largura_barra * (self.vida / self.vida_max))
            # Muda cor baseado na vida restante
            if self.vida / self.vida_max > 0.6:
                cor_vida = (0, 200, 0)  # Verde
            elif self.vida / self.vida_max > 0.3:
                cor_vida = (255, 165, 0)  # Laranja
            else:
                cor_vida = (255, 0, 0)  # Vermelho
                
            pygame.draw.rect(tela, cor_vida, (x, y, vida_width, altura_barra))

    # ------------------------
    # NOVO: Métodos utilitários
    # ------------------------
    @property
    def esta_vivo(self):
        return self.ativo and self.vida > 0

    def respawn(self, x, y):
        """Recria o inimigo em uma posição específica"""
        self.rect.topleft = (x, y)
        self.vida = self.vida_max
        self.ativo = True
        self.cooldown_ataque = 0
        self.cor_tempo = 0

    def distancia_para_jogador(self, jogador):
        """Calcula distância até o jogador"""
        dx = jogador.rect.centerx - self.rect.centerx
        dy = jogador.rect.centery - self.rect.centery
        return (dx**2 + dy**2)**0.5

    # ------------------------
    # NOVO: Diferentes tipos de inimigos
    # ------------------------
    @classmethod
    def criar_goblin(cls, x, y):
        inimigo = cls(x, y)
        inimigo.vida_max = 80
        inimigo.vida = 80
        inimigo.velocidade = 2.0
        inimigo.dano = 8
        inimigo.xp_drop = 15
        return inimigo

    @classmethod
    def criar_orc(cls, x, y):
        inimigo = cls(x, y)
        inimigo.vida_max = 150
        inimigo.vida = 150
        inimigo.velocidade = 1.2
        inimigo.dano = 12
        inimigo.xp_drop = 25
        return inimigo
