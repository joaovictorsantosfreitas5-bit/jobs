import pygame
from utils import *
from utils import carregar_spritesheet, criar_particulas
from inventario import Item, InventarioVisual

class Personagem:
    def __init__(self, x, y, nome="Jogador", imagem_path="assets/jogador_sprites.png"):
        # Nome
        self.nome = nome

        # ------------------------
        # Sprites e animações
        # ------------------------
        self.frame_w = 64
        self.frame_h = 64
        
        # Carrega spritesheet - CORREÇÃO: função mais robusta
        try:
            sprites = carregar_spritesheet(imagem_path, self.frame_w, self.frame_h, rows=3, cols=4)
            self.sprites_parado = sprites[0] if len(sprites) > 0 else []
            self.sprites_andar = sprites[1] if len(sprites) > 1 else []
            self.sprites_ataque = sprites[2] if len(sprites) > 2 else []
        except Exception as e:
            print(f"Erro ao carregar spritesheet: {e}")
            # Fallback para imagem única
            fallback_img = carregar_imagem("assets/jogador.png", 50, 50)
            self.sprites_parado = [fallback_img]
            self.sprites_andar = [fallback_img]
            self.sprites_ataque = [fallback_img]

        # CORREÇÃO: Verifica se as listas não estão vazias
        if not self.sprites_parado:
            fallback = carregar_imagem("assets/jogador.png", 50, 50)
            self.sprites_parado = [fallback]
            self.sprites_andar = [fallback] if not self.sprites_andar else self.sprites_andar
            self.sprites_ataque = [fallback] if not self.sprites_ataque else self.sprites_ataque

        self.anim_parado = Animator(self.sprites_parado, fps=6, loop=True)
        self.anim_andar = Animator(self.sprites_andar, fps=10, loop=True)
        self.anim_ataque = Animator(self.sprites_ataque, fps=14, loop=False)

        self.imagem = self.anim_parado.get_frame()
        self.rect = pygame.Rect(0, 0, self.frame_w, self.frame_h)
        self.rect.center = (x, y)

        # ------------------------
        # Atributos RPG
        # ------------------------
        self.velocidade = 5
        self.vida_max = 100
        self.vida = self.vida_max
        self.experiencia = 0
        self.nivel = 1
        self.xp_para_proximo = 100
        self.moedas = 0
        self.inimigos_derrotados = 0

        # Ataque corpo-a-corpo
        self.atacando = False
        self.atk_cooldown = 0
        self.atk_tempo = 0
        self.atk_cooldown_max = 20
        self.atk_reach = 60
        self.atk_dano = 50

        # Direção e invencibilidade
        self.direcao = 1  # 1 = direita, -1 = esquerda
        self.invencivel_tempo = 0

        # ------------------------
        # Inventário
        # ------------------------
        self.inventario = [None] * 40  # 5x8 slots
        self.inventario_visual = InventarioVisual(self)
        self.inicializar_itens_exemplo()

        # ------------------------
        # Som de ataque - CORREÇÃO: tratamento de erro
        # ------------------------
        try:
            self.som_ataque = carregar_som("assets/som_ataque.wav")
        except:
            print("AVISO: Som de ataque não encontrado")
            self.som_ataque = None

    # ------------------------
    # Inicialização de itens
    # ------------------------
    def inicializar_itens_exemplo(self):
        """CORREÇÃO: Com tratamento de erro para assets faltantes"""
        itens_base = [
            (0, "Espada de Ferro", "Uma espada básica para combate", "assets/espada.png"),
            (1, "Poção de Vida", "Restaura 30 pontos de vida", "assets/pocao_vida.png"),
            (2, "Poção de Mana", "Restaura 20 pontos de mana", "assets/pocao_mana.png"),
            (8, "Armadura de Couro", "Proteção básica contra ataques", "assets/armadura.png")
        ]
        
        for slot, nome, desc, img_path in itens_base:
            try:
                self.inventario[slot] = Item(nome, desc, img_path)
            except Exception as e:
                print(f"AVISO: Não foi possível carregar item {nome}: {e}")

    # ------------------------
    # Movimento - CORREÇÃO: lógica de animação melhorada
    # ------------------------
    def mover(self, teclas):
        moved = False
        dx, dy = 0, 0
        
        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            dy -= self.velocidade
            moved = True
        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            dy += self.velocidade
            moved = True
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            dx -= self.velocidade
            self.direcao = -1
            moved = True
        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            dx += self.velocidade
            self.direcao = 1
            moved = True

        # CORREÇÃO: Move o rect primeiro, depois aplica clamp
        self.rect.x += dx
        self.rect.y += dy
        self.rect.clamp_ip(pygame.display.get_surface().get_rect())

        # CORREÇÃO: Lógica de animação mais robusta
        if self.atacando:
            self.anim_ataque.update()
            if not self.anim_ataque.ativo:
                self.atacando = False
                self.anim_ataque.reset()
                self.atk_cooldown = self.atk_cooldown_max
        elif moved:
            self.anim_andar.update()
        else:
            self.anim_parado.update()

        # Atualiza cooldowns
        if self.invencivel_tempo > 0:
            self.invencivel_tempo -= 1
        if self.atk_cooldown > 0:
            self.atk_cooldown -= 1

    # ------------------------
    # Ataque - CORREÇÃO: lógica de hitbox melhorada
    # ------------------------
    def iniciar_ataque(self):
        if self.atk_cooldown > 0 or self.atacando:
            return False
        self.atacando = True
        self.atk_tempo = 0
        self.anim_ataque.reset()
        if self.som_ataque:
            try: 
                self.som_ataque.play()
            except: 
                pass
        return True

    def aplicar_ataque(self, inimigos):
        if not self.atacando or self.atk_tempo < 4 or self.atk_tempo > 10:
            return
            
        # CORREÇÃO: Hitbox de ataque mais precisa
        alcance_rect = pygame.Rect(0, 0, self.atk_reach, self.rect.height * 0.8)
        
        if self.direcao >= 0:  # Direita
            alcance_rect.midleft = self.rect.midright
        else:  # Esquerda
            alcance_rect.midright = self.rect.midleft
            
        alcance_rect.centery = self.rect.centery

        for inimigo in inimigos:
            if (inimigo.ativo and 
                alcance_rect.colliderect(inimigo.rect) and 
                hasattr(inimigo, 'receber_dano')):
                inimigo.receber_dano(self.atk_dano, self)
                criar_particulas(inimigo.rect.centerx, inimigo.rect.centery, quantidade=8)
        
        self.atk_tempo = 11  # Previne múltiplos hits no mesmo ataque

    # ------------------------
    # Sistema de Level Up - NOVO: adicione esta função
    # ------------------------
    def ganhar_experiencia(self, xp):
        self.experiencia += xp
        if self.experiencia >= self.xp_para_proximo:
            self.nivel_up()

    def nivel_up(self):
        self.nivel += 1
        self.experiencia -= self.xp_para_proximo
        self.xp_para_proximo = int(self.xp_para_proximo * 1.5)  # Aumenta XP necessário
        self.vida_max += 20
        self.vida = self.vida_max  # Cura completamente
        self.atk_dano += 5
        
        print(f"🎉 {self.nome} subiu para o nível {self.nivel}!")

    # ------------------------
    # Inventário
    # ------------------------
    def handle_inventario_key(self, key):
        return self.inventario_visual.handle_key(key)

    def handle_inventario_click(self, pos):
        return self.inventario_visual.handle_click(pos)

    # ------------------------
    # Desenho - CORREÇÕES: lógica de frame e coordenadas
    # ------------------------
    def desenhar(self, tela):
        # CORREÇÃO: Lógica de seleção de frame mais clara
        if self.atacando:
            frame = self.anim_ataque.get_frame()
        elif self.anim_andar.timer > 0 or any([
            pygame.key.get_pressed()[key] for key in [pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d, 
                                                     pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT]
        ]):
            frame = self.anim_andar.get_frame()
        else:
            frame = self.anim_parado.get_frame()

        # Fallback caso frame seja None
        if frame is None:
            try:
                frame = carregar_imagem("assets/jogador.png", 50, 50)
            except:
                # Fallback extremo: retângulo colorido
                frame = pygame.Surface((50, 50), pygame.SRCALPHA)
                pygame.draw.rect(frame, (255, 0, 0), (0, 0, 50, 50))

        # Aplica flip baseado na direção
        frame_to_draw = pygame.transform.flip(frame, self.direcao < 0, False)
        tela.blit(frame_to_draw, self.rect)

        # Barra de vida - CORREÇÃO: posicionamento relativo
        largura_barra = 50
        altura_barra = 6
        pos_x = self.rect.x
        pos_y = self.rect.y - 10
        
        pygame.draw.rect(tela, (100, 0, 0), (pos_x, pos_y, largura_barra, altura_barra))
        vida_width = int(largura_barra * (self.vida / self.vida_max))
        pygame.draw.rect(tela, (0, 200, 0), (pos_x, pos_y, vida_width, altura_barra))

    def desenhar_hud(self, tela):
        """CORREÇÃO: Usa constantes definidas no módulo principal"""
        try:
            from __main__ import LARGURA, FONTE  # Importa do main se necessário
        except:
            # Fallback caso não esteja disponível
            LARGURA = 800
            FONTE = pygame.font.Font(None, 24)
            
        padding = 10
        
        # Vida
        vida_text = FONTE.render(f"Vida: {int(self.vida)}/{self.vida_max}", True, (255, 255, 255))
        tela.blit(vida_text, (padding, padding))
        
        # XP
        xp_frac = min(200, int(200 * (self.experiencia / self.xp_para_proximo))) if self.xp_para_proximo > 0 else 200
        pygame.draw.rect(tela, (80, 80, 80), (padding, padding + 40, 200, 10))
        pygame.draw.rect(tela, (70, 130, 180), (padding, padding + 40, xp_frac, 10))
        
        # Nível
        niv_text = FONTE.render(f"Nível: {self.nivel}", True, (255, 255, 255))
        tela.blit(niv_text, (padding, padding + 60))
        
        # Moedas
        moedas_text = FONTE.render(f"Moedas: {self.moedas}", True, (255, 255, 0))
        tela.blit(moedas_text, (padding, padding + 100))
        
        # Instrução inventário
        inv_text = FONTE.render("Pressione I para abrir inventário", True, (200, 200, 200))
        tela.blit(inv_text, (LARGURA - inv_text.get_width() - 10, 10))

    def desenhar_inventario(self, tela):
        self.inventario_visual.draw(tela)

    # ------------------------
    # NOVO: Método para receber dano
    # ------------------------
    def receber_dano(self, dano):
        if self.invencivel_tempo > 0:
            return False
            
        self.vida = max(0, self.vida - dano)
        self.invencivel_tempo = 30  # ~0.5 segundos de invencibilidade
        return True

    # ------------------------
    # NOVO: Método para verificar morte
    # ------------------------
    @property
    def esta_vivo(self):
        return self.vida > 0

