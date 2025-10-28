
# npc.py - SISTEMA DE NPC SIMPLIFICADO APENAS PARA MISSÃO

import pygame
import random
from pygame.math import Vector2
from utils import FONTE, criar_particulas, world_to_screen, screen_to_world

class NPC:
    def __init__(self, x, y, falas=None, missao=None, opcoes=None, nome="NPC", tipo="aldeao"):
        # CONFIGURAÇÃO FÍSICA
        self.rect = pygame.Rect(0, 0, 50, 50)
        self.rect.center = (int(x), int(y))
        self.pos = Vector2(x, y)
        self.tipo = tipo

        # ÁREA DE MOVIMENTO REDUZIDA
        self.area_restrita = pygame.Rect(x - 40, y - 40, 80, 80)
        self.pos_base = Vector2(x, y)

        # SISTEMA DE DIÁLOGO
        self.dialog_tree = self._construir_arvore_dialogo(falas)
        self.root_id = next(iter(self.dialog_tree)) if self.dialog_tree else None
        
        # ESTADOS DE INTERAÇÃO
        self.dialogo_ativo = False
        self.current_node = self.root_id
        self.pode_interagir = False
        self.jogador_dialogo = None
        self.aguardando_resposta = False

        # SISTEMA DE MISSÃO
        self.missao_original = missao.copy() if missao else None
        self.missao = missao or None
        self.missao_ativa = False
        self.missao_concluida = False
        self.missao_concluida_count = 0

        # IDENTIFICAÇÃO
        self.nome = nome
        self.opcoes = opcoes or []

        # CONFIGURAÇÃO POR TIPO
        self.configurar_por_tipo(tipo)

    def configurar_por_tipo(self, tipo):
        """Configura NPC baseado no tipo"""
        tipos_config = {
            "aldeao": {
                "cor": (50, 200, 50),
                "raio_interacao": 80,
            },
            "mercador": {
                "cor": (200, 150, 50),
                "raio_interacao": 70,
            },
            "guarda": {
                "cor": (100, 100, 200),
                "raio_interacao": 90,
            },
            "misterioso": {
                "cor": (150, 50, 150),
                "raio_interacao": 60,
            }
        }
        
        config = tipos_config.get(tipo, tipos_config["aldeao"])
        self.cor_base = config["cor"]
        self.raio_interacao = config["raio_interacao"]

    def _construir_arvore_dialogo(self, falas):
        """Constrói árvore de diálogo dinâmica"""
        if isinstance(falas, dict):
            return falas
        
        dialog_tree = {}
        if falas:
            for i, linha in enumerate(falas):
                node_id = i
                opcoes = []
                
                # Adiciona opções para o último diálogo
                if i == len(falas) - 1:
                    opcoes = [
                        ("Aceitar missão", None, self.efeito_aceitar_missao),
                        ("Recusar", None, self.efeito_recusar)
                    ]
                
                dialog_tree[node_id] = {
                    "texto": linha, 
                    "opcoes": opcoes,
                    "efeito": None
                }
        
        return dialog_tree

    def atualizar(self, jogador=None):
        """Atualiza estado do NPC"""
        self.atualizar_posicao()
        
        if jogador:
            self.verificar_proximidade(jogador)

    def atualizar_posicao(self):
        """Mantém NPC na área restrita (movimento mínimo)"""
        if not self.area_restrita.collidepoint(self.rect.center):
            direcao = (self.pos_base - Vector2(self.rect.center)).normalize()
            self.rect.center += direcao * 2
            self.rect.clamp_ip(self.area_restrita)

    def resetar_missao(self):
        """Reseta missão para repetição"""
        if self.missao_original:
            self.missao = self.missao_original.copy()
            self.missao_ativa = False
            self.missao_concluida = False
            
            # AUMENTA DIFICULDADE A CADA REPETIÇÃO
            if self.missao_concluida_count > 0:
                bonus_dificuldade = self.missao_concluida_count
                self.missao["objetivo"] = self.missao_original["objetivo"] + (bonus_dificuldade * 2)
                self.missao["recompensa_xp"] = self.missao_original["recompensa_xp"] + (bonus_dificuldade * 15)
                self.missao["recompensa_moedas"] = self.missao_original["recompensa_moedas"] + (bonus_dificuldade * 8)

    def abrir_dialogo(self, jogador):
        """Abre diálogo"""
        if self.dialogo_ativo:
            return
            
        self.dialogo_ativo = True
        self.current_node = self.root_id
        self.jogador_dialogo = jogador
        self.aguardando_resposta = False
        
        # EFEITO VISUAL
        criar_particulas(self.rect.centerx, self.rect.centery, 
                       quantidade=8, cor=self.cor_base)
        
        # PARAR MOVIMENTO DO JOGADOR
        jogador.velocidade_temp = jogador.velocidade
        jogador.velocidade = 0

    def avancar_dialogo(self):
        """Avança diálogo"""
        if not self.dialogo_ativo or self.aguardando_resposta:
            return
        
        node = self.dialog_tree.get(self.current_node)
        if not node:
            self.fechar_dialogo()
            return
        
        # Se tem opções, espera resposta do jogador
        if node.get("opcoes"):
            self.aguardando_resposta = True
            return
        
        # Busca próximo nó sequencial
        keys = sorted(self.dialog_tree.keys())
        current_idx = keys.index(self.current_node) if self.current_node in keys else -1
        
        if current_idx >= 0 and current_idx + 1 < len(keys):
            self.current_node = keys[current_idx + 1]
        else:
            self.fechar_dialogo()

    def fechar_dialogo(self):
        """Fecha diálogo"""
        self.dialogo_ativo = False
        self.aguardando_resposta = False
        
        if self.jogador_dialogo:
            self.jogador_dialogo.velocidade = self.jogador_dialogo.velocidade_temp
            self.jogador_dialogo = None

    def escolher_opcao(self, tecla, jogador):
        """Processa escolha de opção do jogador"""
        if not self.aguardando_resposta:
            return
            
        key_map = {pygame.K_1: 0, pygame.K_2: 1}
        idx = key_map.get(tecla, None)
        
        node = self.dialog_tree.get(self.current_node, {})
        opcoes = node.get("opcoes", [])
        
        if idx is None or idx >= len(opcoes):
            return
            
        texto, destino, efeito = opcoes[idx]
        
        # APLICAR EFEITO
        if efeito:
            efeito(self, jogador)
        
        # MUDAR PARA PRÓXIMO NÓ
        if destino is None:
            self.fechar_dialogo()
        else:
            self.current_node = destino
            self.aguardando_resposta = False

    def verificar_proximidade(self, jogador):
        """Verifica se jogador está perto o suficiente para interagir"""
        dist = Vector2(jogador.rect.center).distance_to(Vector2(self.rect.center))
        self.pode_interagir = dist < self.raio_interacao
        return self.pode_interagir

    def tentar_interagir(self, eventos, jogador, camera_offset=None):
        """Sistema de interação"""
        interagiu = False
        
        for evento in eventos:
            # INTERAÇÃO POR TECLA E
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_e:
                if self.pode_interagir and not self.dialogo_ativo:
                    self.processar_interacao(jogador)
                    interagiu = True
                    break
            
            # INTERAÇÃO POR CLIQUE
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.verificar_clique(evento.pos, camera_offset) and not self.dialogo_ativo:
                    self.processar_interacao(jogador)
                    interagiu = True
                    break
        
        return interagiu

    def verificar_clique(self, mouse_pos, camera_offset):
        """Verifica se NPC foi clicado"""
        if camera_offset:
            mouse_world_x, mouse_world_y = screen_to_world(mouse_pos, camera_offset)
        else:
            mouse_world_x, mouse_world_y = mouse_pos
        
        return self.rect.collidepoint((mouse_world_x, mouse_world_y))

    def processar_interacao(self, jogador):
        """Processa início de interação"""
        criar_particulas(self.rect.centerx, self.rect.y - 30, 
                       quantidade=6, cor=(255, 255, 100))
        
        # RESETAR MISSÃO SE CONCLUÍDA
        if self.missao_concluida:
            self.resetar_missao()
            if hasattr(jogador, 'resetar_missao'):
                jogador.resetar_missao()
        
        self.abrir_dialogo(jogador)

    def verificar_missao(self, jogador):
        """Verifica e conclui missões automaticamente"""
        if not self.missao or not self.missao_ativa or self.missao_concluida:
            return False
            
        objetivo = self.missao.get("objetivo", 0)
        if jogador.inimigos_derrotados_missao >= objetivo:
            self.concluir_missao(jogador)
            return True
        
        return False

    def concluir_missao(self, jogador):
        """Conclui missão e dá recompensas"""
        xp = self.missao.get("recompensa_xp", 0)
        moedas = self.missao.get("recompensa_moedas", 0)
        
        # DAR RECOMPENSAS
        jogador.add_xp(xp)
        jogador.moedas += moedas
        
        # EFEITOS VISUAIS
        criar_particulas(jogador.rect.centerx, jogador.rect.centery, 
                       quantidade=15, cor=(255, 215, 0))
        
        # ATUALIZAR ESTADO
        self.missao_concluida = True
        self.missao_ativa = False
        self.missao_concluida_count += 1
        
        # ATUALIZAR DIÁLOGO
        self.atualizar_dialogo_pos_missao()
        
        # FEEDBACK
        if hasattr(jogador, 'adicionar_mensagem_sistema'):
            jogador.adicionar_mensagem_sistema(
                f"Missão Concluída! +{xp} XP, +{moedas} moedas", 
                (255, 215, 0)
            )

    def atualizar_dialogo_pos_missao(self):
        """Atualiza árvore de diálogo após missão"""
        agradecimento_id = max(self.dialog_tree.keys()) + 10
        
        if self.missao_concluida_count > 1:
            texto = f"Obrigado novamente! Você já me ajudou {self.missao_concluida_count} vezes!"
        else:
            texto = self.missao.get("texto_agradecimento", "Muito obrigado por me ajudar!")
        
        self.dialog_tree[agradecimento_id] = {
            "texto": texto, 
            "opcoes": [
                ("Aceitar novamente", None, NPC.efeito_aceitar_missao),
                ("Adeus", None, NPC.efeito_recusar)
            ]
        }
        self.root_id = agradecimento_id

    def desenhar(self, tela):
        """Desenha NPC"""
        camera_offset = (0, 0)
        pos_tela = world_to_screen((self.rect.x, self.rect.y), camera_offset)
        
        # CORPO PRINCIPAL
        pygame.draw.rect(tela, self.cor_base, (pos_tela[0], pos_tela[1], 50, 50))
        pygame.draw.rect(tela, (255, 255, 255), (pos_tela[0], pos_tela[1], 50, 50), 2)
        
        # ROSTO
        self.desenhar_rosto(tela, pos_tela)
        
        # INDICADOR DE INTERAÇÃO
        if self.pode_interagir and not self.dialogo_ativo:
            self.desenhar_indicador_interacao(tela, pos_tela)
        
        # NOME
        self.desenhar_nome(tela, pos_tela)
        
        # INDICADOR DE MISSÃO
        if self.missao_ativa and not self.missao_concluida:
            self.desenhar_indicador_missao(tela, pos_tela)

    def desenhar_rosto(self, tela, pos_tela):
        """Desenha rosto simples"""
        x, y = pos_tela
        
        # Olhos
        pygame.draw.circle(tela, (255, 255, 255), (x + 15, y + 20), 6)
        pygame.draw.circle(tela, (255, 255, 255), (x + 35, y + 20), 6)
        # Boca
        pygame.draw.arc(tela, (0, 0, 0), (x + 17, y + 25, 16, 8), 0, 3.14, 2)

    def desenhar_indicador_interacao(self, tela, pos_tela):
        """Desenha indicador de interação disponível"""
        x, y = pos_tela
        
        # Círculo amarelo
        pygame.draw.circle(tela, (255, 255, 0), (x + 25, y - 20), 8)
        
        # Texto "E"
        fonte_pequena = pygame.font.Font(None, 16)
        texto_e = fonte_pequena.render("E", True, (0, 0, 0))
        tela.blit(texto_e, (x + 25 - texto_e.get_width()//2, y - 25))

    def desenhar_indicador_missao(self, tela, pos_tela):
        """Desenha indicador de missão ativa"""
        x, y = pos_tela
        pygame.draw.circle(tela, (0, 255, 0), (x + 45, y - 10), 6)

    def desenhar_nome(self, tela, pos_tela):
        """Desenha nome do NPC"""
        name_surf = FONTE.render(self.nome, True, (255, 255, 255))
        tela.blit(name_surf, (pos_tela[0] + 25 - name_surf.get_width()//2, pos_tela[1] - 25))

    def desenhar_dialogo(self, tela):
        """Desenha caixa de diálogo"""
        if not self.dialogo_ativo:
            return
            
        node = self.dialog_tree.get(self.current_node, {"texto": "", "opcoes": []})
        w, h = 600, 180
        x = (tela.get_width() - w) // 2
        y = tela.get_height() - h - 20
        
        # FUNDO
        bg = pygame.Surface((w, h))
        bg.fill((20, 20, 30))
        pygame.draw.rect(bg, (200, 200, 200), bg.get_rect(), 2)
        tela.blit(bg, (x, y))
        
        # CABEÇALHO
        nome_texto = FONTE.render(f"{self.nome}:", True, (255, 255, 100))
        tela.blit(nome_texto, (x + 10, y + 10))
        
        # TEXTO
        texto = node.get("texto", "")
        self.desenhar_texto_formatado(tela, texto, x + 10, y + 40, w - 20)
        
        # OPÇÕES
        if self.aguardando_resposta:
            self.desenhar_opcoes_dialogo(tela, node.get("opcoes", []), x, y, h)

    def desenhar_texto_formatado(self, tela, texto, x, y, largura_max):
        """Desenha texto com quebra de linha"""
        fonte_dialogo = pygame.font.Font(None, 22)
        palavras = texto.split(' ')
        linhas = []
        linha_atual = ""
        
        for palavra in palavras:
            teste_linha = linha_atual + (" " if linha_atual else "") + palavra
            if len(teste_linha) <= 65:
                linha_atual = teste_linha
            else:
                if linha_atual:
                    linhas.append(linha_atual)
                linha_atual = palavra
        
        if linha_atual:
            linhas.append(linha_atual)
        
        for i, linha in enumerate(linhas[:4]):
            texto_surf = fonte_dialogo.render(linha, True, (255, 255, 255))
            tela.blit(texto_surf, (x, y + i * 24))

    def desenhar_opcoes_dialogo(self, tela, opcoes, x, y, h):
        """Desenha opções de diálogo"""
        fonte_opcoes = pygame.font.Font(None, 20)
        
        for i, (texto_opcao, destino, efeito) in enumerate(opcoes):
            y_opcao = y + h - 80 + i * 25
            texto = fonte_opcoes.render(f"{i+1}. {texto_opcao}", True, (200, 200, 180))
            tela.blit(texto, (x + 20, y_opcao))

    # EFEITOS DE DIÁLOGO
    @staticmethod
    def efeito_aceitar_missao(npc, jogador):
        npc.missao_ativa = True
        npc.dialogo_ativo = False
        jogador.inimigos_derrotados_missao = 0
        
        criar_particulas(npc.rect.centerx, npc.rect.centery, 
                       quantidade=8, cor=(0, 255, 0))
        
        if hasattr(jogador, 'adicionar_mensagem_sistema'):
            jogador.adicionar_mensagem_sistema("Missão aceita! Derrote os inimigos.", (0, 255, 0))

    @staticmethod
    def efeito_recusar(npc, jogador):
        npc.dialogo_ativo = False
