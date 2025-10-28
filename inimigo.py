# inimigo.py - SISTEMA DE COMBATE REFORMULADO - CORRIGIDO

import pygame, random
from pygame.math import Vector2
from utils import criar_particulas, world_to_screen

class Inimigo:
    def __init__(self, x, y, tipo="base"):
        self.rect = pygame.Rect(0, 0, 50, 50)
        self.rect.center = (x, y)
        self.pos = Vector2(self.rect.center)
        self.vel = Vector2(0, 0)
        self.tipo = tipo
        self.ativo = True  # ADICIONADO: Atributo ativo faltante

        # ATRIBUTOS POR TIPO
        self.configurar_por_tipo(tipo)

        # SISTEMA DE ESTADOS
        self.estado = "patrulha"  # patrulha, perseguicao, ataque, fugindo, morto
        self.estado_timer = 0
        
        # ÁREA DE PATRULHA INTELIGENTE
        self.pos_base = Vector2(x, y)
        self.area_patrulha = pygame.Rect(x - 150, y - 100, 300, 200)
        self.patrol_points = self.gerar_pontos_patrulha()
        self.patrol_index = 0
        
        # CONFIGURAÇÕES DE MOVIMENTO
        self.speed_patrol = 0.4
        self.speed_chase = 1.0
        self.visao_raio = self.atributos["visao"]
        self.attack_range = self.atributos["alcance_ataque"]
        self.attack_cooldown = 0
        self.attack_cooldown_max = self.atributos["velocidade_ataque"]

        # SISTEMA DE COMPORTAMENTO
        self.agressividade = self.atributos["agressividade"]  # 0-100
        self.cautela = self.atributos["cautela"]  # 0-100
        
        # SISTEMA DE DROPS MELHORADO
        self.drop_moedas = self.atributos["drop_moedas"]
        self.drop_item_chance = self.atributos["drop_item_chance"]
        
        # SISTEMA VISUAL AVANÇADO
        self.dano_textos = []
        self.invencivel_tempo = 0
        self.efeitos_visuais = []
        self.alertado = False

    def configurar_por_tipo(self, tipo):
        """Configura atributos baseados no tipo de inimigo"""
        tipos_config = {
            "base": {
                "vida_max": 60, "forca": 8, "defesa": 2,
                "visao": 250, "alcance_ataque": 48, "velocidade_ataque": 60,
                "agressividade": 70, "cautela": 30,
                "drop_moedas": (3, 15), "drop_item_chance": 0.2,
                "cor": (200, 50, 50), "xp": 15
            },
            "ranged": {
                "vida_max": 40, "forca": 6, "defesa": 1,
                "visao": 350, "alcance_ataque": 150, "velocidade_ataque": 90,
                "agressividade": 50, "cautela": 60,
                "drop_moedas": (2, 10), "drop_item_chance": 0.3,
                "cor": (150, 50, 150), "xp": 20
            },
            "tanque": {
                "vida_max": 120, "forca": 5, "defesa": 6,
                "visao": 200, "alcance_ataque": 55, "velocidade_ataque": 80,
                "agressividade": 80, "cautela": 20,
                "drop_moedas": (5, 20), "drop_item_chance": 0.15,
                "cor": (100, 100, 200), "xp": 25
            },
            "rapido": {
                "vida_max": 35, "forca": 4, "defesa": 1,
                "visao": 300, "alcance_ataque": 45, "velocidade_ataque": 40,
                "agressividade": 90, "cautela": 10,
                "drop_moedas": (1, 8), "drop_item_chance": 0.25,
                "cor": (50, 200, 50), "xp": 12
            }
        }
        
        config = tipos_config.get(tipo, tipos_config["base"])
        self.atributos = config
        self.vida_max = config["vida_max"]
        self.vida = self.vida_max
        self.forca = config["forca"]
        self.defesa = config["defesa"]
        self.cor_base = config["cor"]
        self.xp_recompensa = config["xp"]

    def gerar_pontos_patrulha(self):
        """Gera pontos de patrulha inteligentes"""
        pontos = []
        for i in range(4):
            angle = (i / 4) * 2 * 3.14159
            dist = random.randint(80, 120)
            x = self.pos_base.x + dist * pygame.math.Vector2(1, 0).rotate(angle * 180/3.14159).x
            y = self.pos_base.y + dist * pygame.math.Vector2(1, 0).rotate(angle * 180/3.14159).y
            
            # Garante que está na área
            x = max(self.area_patrulha.left + 20, min(x, self.area_patrulha.right - 20))
            y = max(self.area_patrulha.top + 20, min(y, self.area_patrulha.bottom - 20))
            
            pontos.append(Vector2(x, y))
        return pontos

    def atualizar_estado(self, jogador, missao_ativa=False):
        """Máquina de estados do inimigo"""
        if not self.ativo or self.estado == "morto":
            return

        dist_jogador = Vector2(jogador.rect.center).distance_to(self.rect.center)
        jogador_na_area = self.area_patrulha.collidepoint(jogador.rect.center)
        vida_baixa = self.vida < self.vida_max * 0.3

        # DECISÃO DE ESTADO
        if not missao_ativa:
            self.estado = "patrulha"
        elif vida_baixa and random.random() < (self.cautela / 100):
            self.estado = "fugindo"
        elif dist_jogador <= self.attack_range:
            self.estado = "ataque"
        elif dist_jogador <= self.visao_raio and jogador_na_area:
            if random.random() < (self.agressividade / 100):
                self.estado = "perseguicao"
                self.alertado = True
            else:
                self.estado = "patrulha"
        else:
            self.estado = "patrulha"

    def mover(self, jogador, todos_inimigos, missao_ativa=False):
        if not self.ativo:
            return

        self.atualizar_estado(jogador, missao_ativa)
        self._atualizar_dano_textos()
        self._atualizar_efeitos_visuais()

        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.invencivel_tempo > 0:
            self.invencivel_tempo -= 1

        # COMPORTAMENTO POR ESTADO
        if self.estado == "patrulha":
            self._comportamento_patrulha()
        elif self.estado == "perseguicao":
            self._comportamento_perseguicao(jogador)
        elif self.estado == "ataque":
            self._comportamento_ataque(jogador)
        elif self.estado == "fugindo":
            self._comportamento_fugir(jogador)

        # APLICAR MOVIMENTO
        self.pos += self.vel
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self.vel *= 0.85

        # RESTRINGIR À ÁREA E EVITAR COLISÕES
        self.rect.clamp_ip(self.area_patrulha)
        self._evitar_colisoes(todos_inimigos)

    def _comportamento_patrulha(self):
        """Comportamento de patrulha com movimento suave"""
        target = self.patrol_points[self.patrol_index]
        self._mover_em_direcao(target, self.speed_patrol * 0.6)
        
        if Vector2(self.rect.center).distance_to(target) < 10:
            self.patrol_index = (self.patrol_index + 1) % len(self.patrol_points)

    def _comportamento_perseguicao(self, jogador):
        """Persegue o jogador com inteligência"""
        self._mover_em_direcao(Vector2(jogador.rect.center), self.speed_chase)
        
        # Efeito visual de alerta
        if not self.alertado:
            self.alertado = True
            criar_particulas(self.rect.centerx, self.rect.centery, 
                           quantidade=8, cor=(255, 200, 0))

    def _comportamento_ataque(self, jogador):
        """Comportamento de ataque com cooldown"""
        self._stop()
        if self.attack_cooldown <= 0:
            self.atacar(jogador)

    def _comportamento_fugir(self, jogador):
        """Foge do jogador quando com vida baixa"""
        direcao_fuga = Vector2(self.rect.center) - Vector2(jogador.rect.center)
        if direcao_fuga.length() > 0:
            direcao_fuga = direcao_fuga.normalize()
            self.vel += direcao_fuga * self.speed_chase * 0.8

    def _evitar_colisoes(self, todos_inimigos):
        """Sistema melhorado de evitar colisões"""
        for outro in todos_inimigos:
            if outro is self or not outro.ativo:
                continue
            if self.rect.colliderect(outro.rect):
                diff = Vector2(self.rect.center) - Vector2(outro.rect.center)
                if diff.length_squared() == 0:
                    diff = Vector2(random.uniform(-1,1), random.uniform(-1,1))
                diff = diff.normalize() * 2.0
                self.pos += diff
                self.rect.center = (int(self.pos.x), int(self.pos.y))

    def _atualizar_dano_textos(self):
        for dano in self.dano_textos[:]:
            dano["timer"] -= 1
            dano["pos"][1] -= 1.2
            if "velocidade" in dano:
                dano["pos"][0] += dano["velocidade"]
            if dano["timer"] <= 0:
                self.dano_textos.remove(dano)

    def _atualizar_efeitos_visuais(self):
        for efeito in self.efeitos_visuais[:]:
            efeito["timer"] -= 1
            if efeito["timer"] <= 0:
                self.efeitos_visuais.remove(efeito)

    def _mover_em_direcao(self, destino, velocidade):
        direcao = (destino - Vector2(self.rect.center))
        if direcao.length() > 0:
            direcao = direcao.normalize()
            self.vel += direcao * velocidade

    def _stop(self):
        self.vel *= 0.1

    def atacar(self, jogador):
        if not self.ativo or self.attack_cooldown > 0:
            return
            
        # CÁLCULO DE DANO COM VARIABILIDADE
        dano_base = self.forca
        variacao = random.uniform(0.8, 1.2)
        dano_final = max(1, int(dano_base * variacao))
        
        jogador.receber_dano(dano_final)
        
        # EFEITO VISUAL DO ATAQUE
        criar_particulas(jogador.rect.centerx, jogador.rect.centery, 
                       quantidade=8, cor=(255, 100, 50))
        
        # SOM DO ATAQUE (se existir)
        self.attack_cooldown = self.attack_cooldown_max
        
        # EFEITO ESPECIAL POR TIPO
        if self.tipo == "ranged":
            criar_particulas(self.rect.centerx, self.rect.centery, 
                           quantidade=12, cor=(150, 50, 255))

    def receber_dano(self, valor, origem=None):
        if not self.ativo or self.invencivel_tempo > 0:
            return
        
        # SISTEMA DE CRÍTICO MELHORADO
        chance_critico = 0.15 if self.tipo == "rapido" else 0.1
        critico = random.random() < chance_critico
        
        if critico:
            dano_final = max(1, (valor * 2) - self.defesa)
            cor_texto = (255, 215, 0)
            texto = f"CRIT! {dano_final}"
            tamanho_fonte = 28
        else:
            dano_final = max(1, valor - self.defesa)
            cor_texto = (255, 50, 50)
            texto = str(dano_final)
            tamanho_fonte = 24
            
        self.vida -= dano_final
        self.invencivel_tempo = 15
        
        # TEXTO DE DANO FLUTUANTE
        self.dano_textos.append({
            "texto": texto,
            "pos": [self.rect.centerx, self.rect.y],
            "timer": 45,
            "cor": cor_texto,
            "velocidade": random.uniform(-0.8, 0.8),
            "tamanho_fonte": tamanho_fonte
        })
        
        # EFEITO VISUAL
        cor_particulas = (255, 200, 50) if critico else (255, 50, 50)
        criar_particulas(self.rect.centerx, self.rect.centery, 
                       quantidade=12, cor=cor_particulas)
        
        # KNOCKBACK APENAS PARA CRÍTICOS
        if critico and origem:
            self.aplicar_knockback(origem)
            
        if self.vida <= 0:
            self.morrer(origem)

    def aplicar_knockback(self, origem):
        """Aplica efeito de recuo melhorado"""
        if hasattr(origem, 'rect'):
            direcao = Vector2(self.rect.center) - Vector2(origem.rect.center)
            if direcao.length() > 0:
                direcao = direcao.normalize()
                forca_knockback = 8 if self.tipo == "rapido" else 5
                self.vel += direcao * forca_knockback

    def morrer(self, origem=None):
        if not self.ativo:
            return
            
        self.ativo = False
        self.estado = "morto"
        
        # EFEITO DE MORTE ESPECIAL POR TIPO
        cores_morte = {
            "base": (255, 100, 50),
            "ranged": (180, 50, 255),
            "tanque": (100, 150, 255),
            "rapido": (50, 255, 100)
        }
        
        cor_morte = cores_morte.get(self.tipo, (255, 215, 0))
        criar_particulas(self.rect.centerx, self.rect.centery, 
                       quantidade=20, cor=cor_morte)
        
        if origem:
            # RECOMPENSAS
            try:
                origem.moedas += random.randint(self.drop_moedas[0], self.drop_moedas[1])
                origem.add_xp(self.xp_recompensa)
                origem.add_inimigo_derrotado()
            except Exception:
                pass
            
            # DROP DE ITENS MELHORADO
            if random.random() < self.drop_item_chance:
                try:
                    for i, slot in enumerate(origem.inventario):
                        if slot is None:
                            from inventario import Item
                            itens_possiveis = [
                                ("Poção de Vida", "Restaura 30 de vida", "assets/pocao_vida.png"),
                                ("Poção de Stamina", "Restaura 50 de stamina", "assets/pocao_mana.png"),
                                ("Elixir de Força", "Aumenta força temporariamente", "assets/elixir.png")
                            ]
                            item_nome, item_desc, item_img = random.choice(itens_possiveis)
                            origem.inventario[i] = Item(item_nome, item_desc, item_img)
                            break
                except Exception:
                    pass

    def desenhar(self, tela):
        if not self.ativo:
            return
            
        camera_offset = (0, 0)
        pos_tela = world_to_screen((self.rect.x, self.rect.y), camera_offset)
        
        # DESENHO BASE POR TIPO
        cor = self.cor_base
        
        # EFEITO DE INVENCIBILIDADE
        if self.invencivel_tempo > 0 and self.invencivel_tempo % 6 < 3:
            surface = pygame.Surface((50, 50), pygame.SRCALPHA)
            pygame.draw.rect(surface, (*cor, 128), (0, 0, 50, 50))
            pygame.draw.rect(surface, (255, 255, 255, 128), (0, 0, 50, 50), 2)
            
            # DETALHES VISUAIS POR TIPO
            self._desenhar_detalhes_tipo(surface)
            tela.blit(surface, pos_tela)
        else:
            pygame.draw.rect(tela, cor, (pos_tela[0], pos_tela[1], 50, 50))
            pygame.draw.rect(tela, (255, 255, 255), (pos_tela[0], pos_tela[1], 50, 50), 2)
            self._desenhar_detalhes_tipo(tela, pos_tela)

        # BARRA DE VIDA MELHORADA
        if self.vida > 0:
            self._desenhar_barra_vida(tela, pos_tela)
        
        # INDICADOR DE ESTADO
        if self.alertado:
            pygame.draw.circle(tela, (255, 100, 0), 
                             (pos_tela[0] + 25, pos_tela[1] - 15), 4)
        
        # DESENHAR TEXTOS DE DANO
        self._desenhar_dano_textos(tela)

    def _desenhar_detalhes_tipo(self, surface, pos_tela=None):
        """Desenha detalhes visuais baseados no tipo"""
        if pos_tela is None:
            # Surface com alpha
            x, y = 0, 0
            is_surface = True
        else:
            x, y = pos_tela
            is_surface = False
            
        cor_olhos = (255, 255, 255)
        
        if self.tipo == "ranged":
            # Olhos mágicos
            pygame.draw.circle(surface, (200, 100, 255), (x + 15, y + 20), 6)
            pygame.draw.circle(surface, (200, 100, 255), (x + 35, y + 20), 6)
        elif self.tipo == "tanque":
            # Armadura
            pygame.draw.rect(surface, (150, 150, 150), (x + 10, y + 10, 30, 15))
        elif self.tipo == "rapido":
            # Olhos rápidos
            pygame.draw.ellipse(surface, cor_olhos, (x + 12, y + 18, 8, 4))
            pygame.draw.ellipse(surface, cor_olhos, (x + 30, y + 18, 8, 4))
        else:
            # Base - olhos normais
            pygame.draw.circle(surface, cor_olhos, (x + 15, y + 20), 4)
            pygame.draw.circle(surface, cor_olhos, (x + 35, y + 20), 4)

    def _desenhar_barra_vida(self, tela, pos_tela):
        """Desenha barra de vida com gradiente"""
        largura = 50
        altura = 6
        x, y = pos_tela[0], pos_tela[1] - 10
        
        # Fundo
        pygame.draw.rect(tela, (50, 0, 0), (x, y, largura, altura))
        
        # Vida atual com gradiente
        ratio_vida = self.vida / self.vida_max
        cor_vida = (
            int(255 * (1 - ratio_vida)),  # Mais vermelho com vida baixa
            int(255 * ratio_vida),        # Mais verde com vida alta
            50
        )
        
        pygame.draw.rect(tela, cor_vida, (x, y, int(largura * ratio_vida), altura))
        pygame.draw.rect(tela, (200, 200, 200), (x, y, largura, altura), 1)

    def _desenhar_dano_textos(self, tela):
        for dano in self.dano_textos:
            fonte_pequena = pygame.font.Font(None, dano.get("tamanho_fonte", 24))
            texto = fonte_pequena.render(dano["texto"], True, dano["cor"])
            camera_offset = (0, 0)
            pos_tela = world_to_screen((dano["pos"][0], dano["pos"][1]), camera_offset)
            tela.blit(texto, (pos_tela[0] - texto.get_width()//2, pos_tela[1]))
