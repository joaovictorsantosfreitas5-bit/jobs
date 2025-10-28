# jogador.py - MODIFICADO COM SISTEMA DE CONVERSÃO

import pygame
import random
from utils import *
from utils import criar_particulas, carregar_spritesheet_organizado, Animator, world_to_screen, screen_to_world  # NOVAS IMPORTACOES
from inventario import Item, InventarioVisual
from classes import SistemaClasses

class Equipamento:
    def __init__(self, nome, tipo, bonus_dano=0, bonus_defesa=0, sprite=None):
        self.nome = nome
        self.tipo = tipo
        self.bonus_dano = bonus_dano
        self.bonus_defesa = bonus_defesa
        self.sprite = sprite

class Jogador:
    def __init__(self, x, y, classe="Mercenário", imagem_path="assets/jogador_sprites.png"):
        # Configuração simples - BLOCO AZUL
        self.rect = pygame.Rect(0, 0, 50, 50)
        self.rect.center = (x, y)

        # ATRIBUTOS DE CLASSE - NOVO
        self.classe = classe
        self.atributos_classe = SistemaClasses.obter_atributos_classe(classe)
        
        # atributos principais - MODIFICADO PARA USAR ATRIBUTOS DA CLASSE
        self.velocidade = self.atributos_classe["velocidade_base"]
        self.velocidade_temp = self.velocidade
        self.vida_max = self.atributos_classe["vida_base"]
        self.vida = self.vida_max
        self.stamina_max = self.atributos_classe["stamina_base"]
        self.stamina = self.stamina_max
        self.stamina_recuperacao = 0.2
        self.stamina_custo_ataque = 12
        self.stamina_custo_corrida = 1.0

        self.experiencia = 0
        self.xp_para_proximo = 100
        self.nivel = 1
        self.moedas = 0
        self.inimigos_derrotados = 0
        
        # CONTADOR DE MISSÃO
        self.inimigos_derrotados_missao = 0
        self.inimigos_derrotados_total = 0

        # combate - SISTEMA MELHORADO - MODIFICADO PARA USAR DANO DA CLASSE
        self.atacando = False
        self.atk_cooldown = 0
        self.atk_tempo = 0
        self.atk_cooldown_max = 20
        self.atk_reach = 35
        self.atk_dano_base = self.atributos_classe["dano_base"]
        self.atk_dano = self.atk_dano_base
        self.dano_ataque_atual = self.atk_dano
        self.combo_index = 0
        self.combo_max = 3
        self.ultimo_ataque = 0
        self.defesa_base = self.atributos_classe["defesa_base"]
        self.defesa = self.defesa_base
        self.direcao = 1
        self.invencivel_tempo = 0
        self.som_ataque = carregar_som("assets/som_ataque.wav")
        self.som_dano = carregar_som("assets/som_dano.wav")
        self.som_levelup = carregar_som("assets/som_levelup.wav")

        # Sistema de feedback visual
        self.ultimo_dano = 0
        self.dano_textos = []
        self.mensagens_sistema = []
        self.equipado_efeito_timer = 0

        self.equipamento = {"arma": None, "armadura": None}
        self.inventario = [None] * 40
        self.inventario_visual = InventarioVisual(self)
        self.inicializar_itens_exemplo()

        # Referência ao mapa (será definida depois)
        self.mapa = None

    def set_mapa(self, mapa):
        """Define a referência ao mapa para conversão de coordenadas"""
        self.mapa = mapa

    def inicializar_itens_exemplo(self):
        self.inventario[0] = Item("Espada de Ferro", "Espada básica", "assets/espada.png")
        self.inventario[1] = Item("Poção de Vida", "Restaura 30 de vida", "assets/pocao_vida.png")
        self.inventario[2] = Item("Poção de Stamina", "Restaura 50 de stamina", "assets/pocao_mana.png")
        self.inventario[8] = Item("Armadura de Couro", "Proteção básica", "assets/armadura.png")

    def usar_item_slot(self, idx):
        item = self.inventario[idx]
        if not item:
            return False
        nome = item.nome.lower()
        if "poção" in nome or "pocao" in nome:
            if "vida" in nome:
                cura = 30
                self.vida = min(self.vida_max, self.vida + cura)
                self.inventario[idx] = None
                self.adicionar_mensagem_sistema(f"Vida recuperada: +{cura}", (0, 255, 0))
                criar_particulas(self.rect.centerx, self.rect.centery, quantidade=8, cor=(0, 255, 0))
                return True
            if "stamina" in nome or "mana" in nome:
                stamina = 50
                self.stamina = min(self.stamina_max, self.stamina + stamina)
                self.inventario[idx] = None
                self.adicionar_mensagem_sistema(f"Stamina recuperada: +{stamina}", (100, 100, 255))
                criar_particulas(self.rect.centerx, self.rect.centery, quantidade=8, cor=(100, 100, 255))
                return True
        if "espada" in nome:
            eq = Equipamento(item.nome, "arma", bonus_dano=10, sprite=item.imagem)
            self.equipar(eq)
            self.inventario[idx] = None
            return True
        if "armadura" in nome:
            eq = Equipamento(item.nome, "armadura", bonus_defesa=5, sprite=item.imagem)
            self.equipar(eq)
            self.inventario[idx] = None
            return True
        return False

    def equipar(self, equipamento: Equipamento):
        equipamento_anterior = self.equipamento[equipamento.tipo]
        self.equipamento[equipamento.tipo] = equipamento
        self.atualizar_atributos_com_equip()
        
        # Feedback visual
        self.equipado_efeito_timer = 30
        self.adicionar_mensagem_sistema(f"Equipado: {equipamento.nome}", (255, 215, 0))
        
        # Devolver item anterior ao inventário se existir
        if equipamento_anterior:
            for i, slot in enumerate(self.inventario):
                if slot is None:
                    self.inventario[i] = Item(equipamento_anterior.nome, "Equipamento", None)
                    break

    def atualizar_atributos_com_equip(self):
        bonus_dano = sum(eq.bonus_dano for eq in self.equipamento.values() if eq)
        bonus_defesa = sum(eq.bonus_defesa for eq in self.equipamento.values() if eq)
        self.atk_dano = self.atk_dano_base + bonus_dano
        self.defesa = self.defesa_base + bonus_defesa

    def adicionar_mensagem_sistema(self, mensagem, cor=(255, 255, 255)):
        """Adiciona mensagem temporária ao sistema"""
        self.mensagens_sistema.append({
            "texto": mensagem,
            "timer": 180,
            "cor": cor
        })

    def atualizar_mensagens_sistema(self):
        """Atualiza timer das mensagens do sistema"""
        for msg in self.mensagens_sistema[:]:
            msg["timer"] -= 1
            if msg["timer"] <= 0:
                self.mensagens_sistema.remove(msg)

    def add_inimigo_derrotado(self):
        """Adiciona um inimigo derrotado para contagem de missão"""
        self.inimigos_derrotados_missao += 1
        self.inimigos_derrotados_total += 1

    def mover(self, teclas):
        moved = False
        corrida = teclas[pygame.K_LSHIFT] or teclas[pygame.K_RSHIFT]
        vel = self.velocidade * (1.8 if corrida and self.stamina > 1 else 1.0)
        if corrida and self.stamina > 0:
            self.stamina -= self.stamina_custo_corrida
        else:
            self.stamina = min(self.stamina_max, self.stamina + self.stamina_recuperacao)

        # MOVIMENTO - COORDENADAS DO MUNDO
        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            self.rect.y -= vel; moved = True
        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            self.rect.y += vel; moved = True
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            self.rect.x -= vel; self.direcao = -1; moved = True
        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            self.rect.x += vel; self.direcao = 1; moved = True

        if self.invencivel_tempo > 0:
            self.invencivel_tempo -= 1
        if self.atk_cooldown > 0:
            self.atk_cooldown -= 1

        # Reset combo se passar muito tempo
        current_time = pygame.time.get_ticks()
        if current_time - self.ultimo_ataque > 1000 and self.combo_index > 0:
            self.combo_index = 0

        if self.atacando:
            self.atk_tempo += 1
            if self.atk_tempo >= 15:
                self.atacando = False
                self.atk_cooldown = self.atk_cooldown_max

        # Atualizar efeitos visuais
        self.atualizar_dano_textos()
        self.atualizar_mensagens_sistema()
        if self.equipado_efeito_timer > 0:
            self.equipado_efeito_timer -= 1

    def iniciar_ataque(self):
        """Sistema de combate melhorado com combo"""
        # CORREÇÃO: Permite buffer de ataque (mais responsivo)
        if (self.atk_cooldown > 0 or self.stamina < self.stamina_custo_ataque):
            return False
        
        # Adicionar combo system
        current_time = pygame.time.get_ticks()
        if current_time - self.ultimo_ataque > 1000:
            self.combo_index = 0
        
        self.combo_index = (self.combo_index % self.combo_max) + 1
        self.stamina -= self.stamina_custo_ataque
        self.atacando = True
        self.atk_tempo = 0
        self.ultimo_ataque = current_time
        
        # Dano baseado no combo
        multiplicador_combo = 1.0 + (self.combo_index * 0.2)
        self.dano_ataque_atual = int(self.atk_dano * multiplicador_combo)
        
        # Feedback visual do combo
        if self.combo_index > 1:
            self.adicionar_mensagem_sistema(f"Combo x{self.combo_index}!", (255, 200, 50))
            criar_particulas(self.rect.centerx, self.rect.centery, 
                           quantidade=6, cor=(255, 200, 50))
        
        if self.som_ataque: 
            self.som_ataque.play()
        return True

    def aplicar_ataque(self, inimigos, missao_ativa=None):
        if not self.atacando:
            return

        # Hitbox mais simples e precisa - COORDENADAS DO MUNDO
        alcance_rect = pygame.Rect(0, 0, self.atk_reach, 40)
        alcance_rect.centery = self.rect.centery

        # Direção baseada no mouse (mais precisa) - CORREÇÃO: usa coordenadas do mundo
        if self.mapa:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            camera_offset = self.mapa.get_camera_offset()
            mouse_world_x, mouse_world_y = screen_to_world((mouse_x, mouse_y), camera_offset)
            
            if mouse_world_x < self.rect.centerx:
                alcance_rect.right = self.rect.left
                self.direcao = -1
            else:
                alcance_rect.left = self.rect.right
                self.direcao = 1
        else:
            # Fallback: usa direção atual do jogador
            if self.direcao < 0:
                alcance_rect.right = self.rect.left
            else:
                alcance_rect.left = self.rect.right

        # Aplica dano em UM frame específico - COORDENADAS DO MUNDO
        if self.atk_tempo == 8:
            acertou_algo = False
            for inimigo in inimigos:
                if inimigo.ativo and alcance_rect.colliderect(inimigo.rect):
                    inimigo.receber_dano(self.dano_ataque_atual, self)
                    criar_particulas(inimigo.rect.centerx, inimigo.rect.centery, 
                                   quantidade=8, cor=(255, 200, 50))
                    acertou_algo = True
                    print(f"✅ Acertou inimigo! Dano: {self.dano_ataque_atual}")

            if acertou_algo:
                criar_particulas(self.rect.centerx, self.rect.centery, 
                               quantidade=4, cor=(255, 100, 50))

    def receber_dano(self, valor):
        if self.invencivel_tempo > 0: 
            return
        dano_real = max(1, valor - self.defesa)
        self.vida -= dano_real
        self.ultimo_dano = dano_real
        
        # Adicionar texto de dano flutuante
        self.dano_textos.append({
            "texto": str(dano_real),
            "pos": [self.rect.centerx, self.rect.y],
            "timer": 60,
            "cor": (255, 50, 50),
            "velocidade": random.uniform(-0.5, 0.5)
        })
        
        criar_particulas(self.rect.centerx, self.rect.centery, quantidade=8)
        if self.som_dano:
            self.som_dano.play()
        self.invencivel_tempo = 30

    def atualizar_dano_textos(self):
        for dano in self.dano_textos[:]:
            dano["timer"] -= 1
            dano["pos"][1] -= 1
            if "velocidade" in dano:
                dano["pos"][0] += dano["velocidade"]
            if dano["timer"] <= 0:
                self.dano_textos.remove(dano)

    def add_xp(self, valor):
        self.experiencia += valor
        nivel_anterior = self.nivel
        while self.experiencia >= self.xp_para_proximo:
            self.experiencia -= self.xp_para_proximo
            self.nivel += 1
            self.vida_max += 10
            self.vida = self.vida_max
            self.xp_para_proximo = int(self.xp_para_proximo * 1.3)
        
        if self.nivel > nivel_anterior:
            self.adicionar_mensagem_sistema(f"Level Up! Nível {self.nivel}", (255, 215, 0))
            criar_particulas(self.rect.centerx, self.rect.centery, quantidade=15, cor=(255, 215, 0))
            if self.som_levelup:
                self.som_levelup.play()

    def atualizar_direcao_mouse(self, mouse_pos, camera_offset=None):
        """Atualiza a direção do jogador baseado na posição do mouse CORRIGIDA"""
        mouse_x, mouse_y = mouse_pos
        
        if camera_offset:
            # CORREÇÃO: Converte coordenadas do mouse para mundo
            mouse_world_x, mouse_world_y = screen_to_world((mouse_x, mouse_y), camera_offset)
        else:
            # Fallback: assume que mouse já está em coordenadas do mundo
            mouse_world_x, mouse_world_y = mouse_x, mouse_y
        
        # Calcula a direção baseada na posição do mouse em relação ao jogador
        if mouse_world_x < self.rect.centerx:
            self.direcao = -1  # Esquerda
        else:
            self.direcao = 1   # Direita

    def atacar_com_mouse(self, mouse_pos, inimigos, camera_offset=None):
        """Sistema de ataque baseado na posição do mouse CORRIGIDO"""
        # Atualiza direção baseada no mouse (com offset)
        self.atualizar_direcao_mouse(mouse_pos, camera_offset)
        
        # Inicia o ataque
        return self.iniciar_ataque()

    def desenhar(self, tela, camera):
        """Desenha o jogador como BLOCO AZUL - MODIFICADO PARA USAR CONVERSÃO"""
        # Aplicar efeito de invencibilidade (piscar)
        alpha = 255
        if self.invencivel_tempo > 0 and self.invencivel_tempo % 6 < 3:
            alpha = 128
        
        # Posição na tela - CORREÇÃO: usa sistema de conversão
        if hasattr(camera, 'get_camera_offset'):
            camera_offset = camera.get_camera_offset()
            pos_tela = world_to_screen((self.rect.x, self.rect.y), camera_offset)
        else:
            pos_tela = (self.rect.x, self.rect.y)
        
        # Desenhar jogador com cor baseada na classe
        cor_base = SistemaClasses.obter_cor_classe(self.classe)
        if alpha < 255:
            # Criar surface com alpha para efeito de piscar
            surface = pygame.Surface((50, 50), pygame.SRCALPHA)
            pygame.draw.rect(surface, (*cor_base, alpha), (0, 0, 50, 50))
            pygame.draw.rect(surface, (255, 255, 255, alpha), (0, 0, 50, 50), 2)
            # Desenhar "cabeça" para identificar direção
            cabeca_x = 35 if self.direcao > 0 else 15
            pygame.draw.circle(surface, (255, 255, 255, alpha), (cabeca_x, 20), 8)
            tela.blit(surface, pos_tela)
        else:
            pygame.draw.rect(tela, cor_base, (pos_tela[0], pos_tela[1], 50, 50))
            pygame.draw.rect(tela, (255, 255, 255), (pos_tela[0], pos_tela[1], 50, 50), 2)
            # Desenhar "cabeça" para identificar direção
            cabeca_x = pos_tela[0] + 35 if self.direcao > 0 else pos_tela[0] + 15
            pygame.draw.circle(tela, (255, 255, 255), (cabeca_x, pos_tela[1] + 20), 8)
        
        # Efeito visual ao equipar item
        if self.equipado_efeito_timer > 0 and self.equipado_efeito_timer % 4 < 2:
            pygame.draw.rect(tela, (255, 215, 0), (pos_tela[0], pos_tela[1], 50, 50), 3)

    def desenhar_info_classe(self, tela):
        """Desenha informações da classe na UI"""
        fonte_pequena = pygame.font.Font(None, 20)
        
        # Informações da classe no canto superior direito
        classe_text = fonte_pequena.render(f"Classe: {self.classe}", True, (255, 255, 255))
        nivel_text = fonte_pequena.render(f"Nível: {self.nivel}", True, (255, 255, 255))
        
        tela.blit(classe_text, (LARGURA - classe_text.get_width() - 10, 10))
        tela.blit(nivel_text, (LARGURA - nivel_text.get_width() - 10, 35))

    def desenhar_ui(self, tela):
        # Barra de vida
        vida_ratio = self.vida / self.vida_max
        barra_vida_w = 200
        barra_vida_h = 20
        barra_vida_x = 10
        barra_vida_y = 10
        
        # Fundo da barra
        pygame.draw.rect(tela, (50, 50, 50), (barra_vida_x, barra_vida_y, barra_vida_w, barra_vida_h))
        # Barra de vida
        pygame.draw.rect(tela, (255, 0, 0), (barra_vida_x, barra_vida_y, barra_vida_w * vida_ratio, barra_vida_h))
        # Borda
        pygame.draw.rect(tela, (255, 255, 255), (barra_vida_x, barra_vida_y, barra_vida_w, barra_vida_h), 2)
        
        # Texto da vida
        fonte = pygame.font.Font(None, 24)
        texto_vida = fonte.render(f"Vida: {int(self.vida)}/{self.vida_max}", True, (255, 255, 255))
        tela.blit(texto_vida, (barra_vida_x + 5, barra_vida_y + 2))

        # Barra de stamina
        stamina_ratio = self.stamina / self.stamina_max
        barra_stamina_y = barra_vida_y + barra_vida_h + 5
        
        pygame.draw.rect(tela, (50, 50, 50), (barra_vida_x, barra_stamina_y, barra_vida_w, barra_vida_h))
        pygame.draw.rect(tela, (100, 100, 255), (barra_vida_x, barra_stamina_y, barra_vida_w * stamina_ratio, barra_vida_h))
        pygame.draw.rect(tela, (255, 255, 255), (barra_vida_x, barra_stamina_y, barra_vida_w, barra_vida_h), 2)
        
        texto_stamina = fonte.render(f"Stamina: {int(self.stamina)}/{self.stamina_max}", True, (255, 255, 255))
        tela.blit(texto_stamina, (barra_vida_x + 5, barra_stamina_y + 2))

        # Informações de nível e experiência
        xp_ratio = self.experiencia / self.xp_para_proximo
        barra_xp_y = barra_stamina_y + barra_vida_h + 5
        
        pygame.draw.rect(tela, (50, 50, 50), (barra_vida_x, barra_xp_y, barra_vida_w, barra_vida_h))
        pygame.draw.rect(tela, (0, 255, 0), (barra_vida_x, barra_xp_y, barra_vida_w * xp_ratio, barra_vida_h))
        pygame.draw.rect(tela, (255, 255, 255), (barra_vida_x, barra_xp_y, barra_vida_w, barra_vida_h), 2)
        
        texto_xp = fonte.render(f"Level {self.nivel} - XP: {self.experiencia}/{self.xp_para_proximo}", True, (255, 255, 255))
        tela.blit(texto_xp, (barra_vida_x + 5, barra_xp_y + 2))

        # Desenhar textos de dano flutuantes
        for dano in self.dano_textos:
            fonte_dano = pygame.font.Font(None, 28)
            texto = fonte_dano.render(dano["texto"], True, dano["cor"])
            # CORREÇÃO: Converte posição do mundo para tela
            if hasattr(self, 'mapa') and self.mapa:
                camera_offset = self.mapa.get_camera_offset()
                pos_tela = world_to_screen((dano["pos"][0], dano["pos"][1]), camera_offset)
            else:
                pos_tela = (dano["pos"][0], dano["pos"][1])
            tela.blit(texto, (pos_tela[0] - texto.get_width() // 2, pos_tela[1]))

        # Desenhar mensagens do sistema
        for i, msg in enumerate(self.mensagens_sistema):
            fonte_msg = pygame.font.Font(None, 26)
            texto = fonte_msg.render(msg["texto"], True, msg["cor"])
            tela.blit(texto, (10, 100 + i * 25))

        # Desenhar combo se ativo
        if self.combo_index > 1:
            fonte_combo = pygame.font.Font(None, 32)
            combo_text = fonte_combo.render(f"COMBO x{self.combo_index}!", True, (255, 200, 50))
            tela.blit(combo_text, (LARGURA - combo_text.get_width() - 20, 20))

        # Desenhar equipamentos
        equip_y = barra_xp_y + barra_vida_h + 10
        if self.equipamento["arma"]:
            texto_arma = fonte.render(f"Arma: {self.equipamento['arma'].nome}", True, (255, 255, 255))
            tela.blit(texto_arma, (barra_vida_x, equip_y))
        if self.equipamento["armadura"]:
            texto_armadura = fonte.render(f"Armadura: {self.equipamento['armadura'].nome}", True, (255, 255, 255))
            tela.blit(texto_armadura, (barra_vida_x, equip_y + 20))

        # NOVO: Desenhar informações da classe
        self.desenhar_info_classe(tela)

    def desenhar_inventario(self, tela):
        self.inventario_visual.desenhar(tela)

    def handle_inventario_key(self, key):
        """Método para lidar com teclas do inventário"""
        return self.inventario_visual.handle_key(key)

    def handle_inventario_click(self, pos):
        """Método para lidar com clicks no inventário"""
        return self.inventario_visual.handle_click(pos)

    def desenhar_hud(self, tela):
        """Método para desenhar HUD (apelido para desenhar_ui)"""
        self.desenhar_ui(tela)

    def resetar_missao(self):
        """Reseta o contador de inimigos da missão atual"""
        self.inimigos_derrotados_missao = 0

    def esta_vivo(self):
        return self.vida > 0

    def get_pos(self):
        return self.rect.center
