# jogo.py - MODIFICADO PARA USAR COLSIÃO DO MAPA TMX E SISTEMA DE TELEPORTE

import pygame, sys
from utils import *
from jogador import Jogador
from npc import NPC
from inimigo import Inimigo
from mapa import Mapa
from classes import SistemaClasses

def desenhar_fundo_jogo(tela):
    tela.fill((40, 40, 60))

class Jogo:
    def __init__(self, username, profile_name, save_manager, player_data=None):
        self.username = username
        self.profile_name = profile_name
        self.save_manager = save_manager
        
        # MODIFICADO: Obtém a classe dos dados do jogador ou usa padrão
        classe_jogador = player_data.get('classe', 'Mercenário') if player_data else 'Mercenário'
        
        # Cria jogador com dados carregados ou padrão - MODIFICADO
        spawn_x = player_data.get('posicao', {}).get('x', LARGURA // 2) if player_data else LARGURA // 2
        spawn_y = player_data.get('posicao', {}).get('y', ALTURA // 2) if player_data else ALTURA // 2
        
        # NOVO: Cria jogador com a classe específica
        self.jogador = Jogador(spawn_x, spawn_y, classe=classe_jogador)
        
        # Mapa - MOVIDO PARA ANTES DO carregar_dados_jogador
        self.mapa = Mapa("inicio")
        
        # Agora define a referência do mapa no jogador - CORREÇÃO: depois de criar o mapa
        self.jogador.set_mapa(self.mapa)
        
        # Carrega dados do jogador se existirem
        if player_data:
            self.carregar_dados_jogador(player_data)

        # APENAS NPC DE MISSÃO - SISTEMA SIMPLIFICADO
        missao_principal = {
            "objetivo": 3, 
            "recompensa_xp": 50, 
            "recompensa_moedas": 30,
            "texto_agradecimento": "Obrigado, herói! Você salvou nossa vila dos monstros!"
        }
        
        falas_missao = [
            "Salve, aventureiro! Nossa vila está sendo atacada por criaturas sombrias.",
            "Os monstros apareceram recentemente e estão aterrorizando nossos aldeões.",
            "Se você puder derrotar 3 dessas criaturas, eu te recompensarei generosamente.",
            "Você aceita esta missão perigosa?"
        ]
        
        dialog_tree = {
            0: {"texto": falas_missao[0], "opcoes":[]},
            1: {"texto": falas_missao[1], "opcoes":[]},
            2: {"texto": falas_missao[2], "opcoes":[]},
            3: {"texto": falas_missao[3], "opcoes":[
                ("Aceitar a missão", None, NPC.efeito_aceitar_missao),
                ("Preciso me preparar primeiro", None, NPC.efeito_recusar)
            ]}
        }

        # APENAS UM NPC DE MISSÃO - POSICIONADO EM ÁREA LIVRE DO MAPA
        self.npcs = [
            NPC(400, 300, falas=dialog_tree, missao=missao_principal, nome="Líder da Vila", tipo="aldeao")
        ]
        
        # Inimigos - DISTRIBUÍDOS EM ÁREAS LIVRES DO MAPA
        self.posicoes_inimigos_originais = [
            (600, 300),   # Inimigo base
            (700, 400),   # Inimigo ranged  
            (500, 500),   # Inimigo tanque
            (800, 350),   # Inimigo rápido
            (550, 450)    # Inimigo base
        ]
        self.inimigos = self.criar_inimigos()

        self.ativo = True
        self.mensagem_temporaria = None
        self.mensagem_timer = 0
        self.auto_save_timer = 0

        # NOVO: Sistema de teleporte entre mapas
        self.mapa_atual = "inicio"

    def criar_inimigos(self):
        """Cria os inimigos com variedade de tipos"""
        tipos = ["base", "ranged", "tanque", "rapido", "base"]
        inimigos = []
        
        for i, (x, y) in enumerate(self.posicoes_inimigos_originais):
            tipo = tipos[i % len(tipos)]
            inimigo = Inimigo(x, y, tipo)
            inimigos.append(inimigo)
        
        return inimigos

    def reiniciar_inimigos(self):
        """Reinicia todos os inimigos para reaparecerem"""
        self.inimigos = self.criar_inimigos()

    # NOVO: Sistema de teleporte entre mapas
    def carregar_novo_mapa(self, nome_mapa, spawn_pos):
        """Carrega um novo mapa e reposiciona o jogador."""
        if not nome_mapa:
            return False
            
        print(f"🔄 Trocando mapa: {self.mapa_atual} → {nome_mapa}")
        
        try:
            # Salva o mapa atual antes de trocar
            mapa_anterior = self.mapa_atual
            
            # Carrega o novo mapa
            self.mapa = Mapa(nome_mapa)
            self.mapa_atual = nome_mapa
            
            # Reposiciona o jogador
            self.jogador.rect.center = spawn_pos
            self.jogador.set_mapa(self.mapa)
            
            # Efeito visual de teleporte
            criar_particulas(self.jogador.rect.centerx, self.jogador.rect.centery, 
                           quantidade=20, cor=(100, 50, 200))
            
            self.mostrar_mensagem_temporaria(f"Teleportado para: {nome_mapa}", (150, 100, 255))
            
            # Reinicia inimigos e NPCs para o novo mapa
            self.reiniciar_conteudo_mapa()
            
            print(f"✅ Mapa carregado com sucesso: {nome_mapa}")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao carregar mapa {nome_mapa}: {e}")
            self.mostrar_mensagem_temporaria(f"Erro ao carregar mapa!", (255, 0, 0))
            return False

    def reiniciar_conteudo_mapa(self):
        """Reinicia inimigos e NPCs baseado no mapa atual"""
        # Limpa inimigos atuais
        self.inimigos = []
        
        # Configura conteúdo baseado no mapa
        if self.mapa_atual == "inicio":
            # Inimigos na área inicial
            self.posicoes_inimigos_originais = [
                (600, 300), (700, 400), (500, 500), (800, 350), (550, 450)
            ]
            
            # NPC da missão principal
            missao_principal = {
                "objetivo": 3, 
                "recompensa_xp": 50, 
                "recompensa_moedas": 30,
                "texto_agradecimento": "Obrigado, herói! Você salvou nossa vila dos monstros!"
            }
            
            falas_missao = [
                "Salve, aventureiro! Nossa vila está sendo atacada por criaturas sombrias.",
                "Os monstros apareceram recentemente e estão aterrorizando nossos aldeões.",
                "Se você puder derrotar 3 dessas criaturas, eu te recompensarei generosamente.",
                "Você aceita esta missão perigosa?"
            ]
            
            dialog_tree = {
                0: {"texto": falas_missao[0], "opcoes":[]},
                1: {"texto": falas_missao[1], "opcoes":[]},
                2: {"texto": falas_missao[2], "opcoes":[]},
                3: {"texto": falas_missao[3], "opcoes":[
                    ("Aceitar a missão", None, NPC.efeito_aceitar_missao),
                    ("Preciso me preparar primeiro", None, NPC.efeito_recusar)
                ]}
            }

            self.npcs = [
                NPC(400, 300, falas=dialog_tree, missao=missao_principal, nome="Líder da Vila", tipo="aldeao")
            ]
            
        elif self.mapa_atual == "castelo":
            # Inimigos mais fortes no castelo
            self.posicoes_inimigos_originais = [
                (800, 400), (900, 500), (700, 600), (1000, 450), (750, 550)
            ]
            
            # NPC do castelo
            falas_castelo = [
                "Bem-vindo ao Castelo Real, aventureiro!",
                "Estamos enfrentando uma invasão de criaturas sombrias nas masmorras.",
                "Se você é corajoso o suficiente, derrote 5 guardas reanimados para provar seu valor.",
                "Aceita este desafio?"
            ]
            
            missao_castelo = {
                "objetivo": 5, 
                "recompensa_xp": 100, 
                "recompensa_moedas": 75,
                "texto_agradecimento": "Incrível! Você é um verdadeiro herói!"
            }
            
            dialog_tree_castelo = {
                0: {"texto": falas_castelo[0], "opcoes":[]},
                1: {"texto": falas_castelo[1], "opcoes":[]},
                2: {"texto": falas_castelo[2], "opcoes":[]},
                3: {"texto": falas_castelo[3], "opcoes":[
                    ("Aceitar o desafio", None, NPC.efeito_aceitar_missao),
                    ("Preciso me equipar melhor", None, NPC.efeito_recusar)
                ]}
            }

            self.npcs = [
                NPC(500, 350, falas=dialog_tree_castelo, missao=missao_castelo, nome="Capitão da Guarda", tipo="guarda")
            ]
        
        # Recria os inimigos
        self.inimigos = self.criar_inimigos()

    def carregar_dados_jogador(self, player_data):
        """Carrega os dados salvos no jogador"""
        self.jogador.nivel = player_data.get('nivel', 1)
        self.jogador.experiencia = player_data.get('experiencia', 0)
        self.jogador.xp_para_proximo = player_data.get('xp_para_proximo', 100)
        self.jogador.vida = player_data.get('vida', 100)
        self.jogador.vida_max = player_data.get('vida_max', 100)
        self.jogador.moedas = player_data.get('moedas', 0)
        self.jogador.inimigos_derrotados = player_data.get('inimigos_derrotados', 0)
        self.jogador.inimigos_derrotados_missao = player_data.get('inimigos_derrotados_missao', 0)
        self.jogador.inimigos_derrotados_total = player_data.get('inimigos_derrotados_total', 0)
        
        if 'classe' in player_data:
            self.jogador.classe = player_data['classe']
            self.jogador.atributos_classe = SistemaClasses.obter_atributos_classe(player_data['classe'])
            
            self.jogador.vida_max = self.jogador.atributos_classe["vida_base"]
            self.jogador.stamina_max = self.jogador.atributos_classe["stamina_base"]
            self.jogador.atk_dano_base = self.jogador.atributos_classe["dano_base"]
            self.jogador.defesa_base = self.jogador.atributos_classe["defesa_base"]
            self.jogador.velocidade = self.jogador.atributos_classe["velocidade_base"]
            
            if self.jogador.vida > self.jogador.vida_max:
                self.jogador.vida = self.jogador.vida_max
            
            self.jogador.atualizar_atributos_com_equip()
        
        posicao = player_data.get('posicao', {})
        if posicao:
            self.jogador.rect.center = (posicao.get('x', LARGURA//2), posicao.get('y', ALTURA//2))

        inventario_data = player_data.get('inventario', [])
        if inventario_data:
            try:
                from inventario import Item
                for i, item_data in enumerate(inventario_data):
                    if item_data and i < len(self.jogador.inventario):
                        self.jogador.inventario[i] = Item(
                            item_data.get('nome', 'Item'),
                            item_data.get('descricao', 'Descrição'),
                            item_data.get('imagem_path')
                        )
            except Exception as e:
                print(f"Erro ao carregar inventário: {e}")

    def salvar_jogo(self):
        """Salva o estado atual do jogo"""
        inventario_data = []
        for item in self.jogador.inventario:
            if item:
                inventario_data.append({
                    'nome': item.nome,
                    'descricao': item.descricao,
                    'imagem_path': getattr(item, 'imagem_path', None)
                })
            else:
                inventario_data.append(None)
        
        equipamento_data = {}
        for tipo, equip in self.jogador.equipamento.items():
            if equip:
                equipamento_data[tipo] = {
                    'nome': equip.nome,
                    'tipo': equip.tipo,
                    'bonus_dano': equip.bonus_dano,
                    'bonus_defesa': equip.bonus_defesa
                }
            else:
                equipamento_data[tipo] = None

        player_data = {
            'nivel': self.jogador.nivel,
            'experiencia': self.jogador.experiencia,
            'xp_para_proximo': self.jogador.xp_para_proximo,
            'vida': self.jogador.vida,
            'vida_max': self.jogador.vida_max,
            'moedas': self.jogador.moedas,
            'inimigos_derrotados': self.jogador.inimigos_derrotados,
            'inimigos_derrotados_missao': self.jogador.inimigos_derrotados_missao,
            'inimigos_derrotados_total': self.jogador.inimigos_derrotados_total,
            'posicao': {
                'x': self.jogador.rect.centerx,
                'y': self.jogador.rect.centery
            },
            'inventario': inventario_data,
            'equipamento': equipamento_data,
            'classe': self.jogador.classe,
            'mapa_atual': self.mapa_atual  # NOVO: Salva o mapa atual
        }
        
        success = self.save_manager.salvar_perfil(self.username, self.profile_name, player_data)
        if success:
            self.mostrar_mensagem_temporaria("Jogo salvo!", (0, 255, 0))
        else:
            self.mostrar_mensagem_temporaria("Erro ao salvar jogo!", (255, 0, 0))

    def mostrar_mensagem_temporaria(self, mensagem, cor):
        self.mensagem_temporaria = {"texto": mensagem, "cor": cor, "timer": 120}

    def atualizar_mensagens(self):
        if self.mensagem_temporaria and self.mensagem_temporaria["timer"] > 0:
            self.mensagem_temporaria["timer"] -= 1
            if self.mensagem_temporaria["timer"] <= 0:
                self.mensagem_temporaria = None

    def desenhar_mensagem_temporaria(self, tela):
        if self.mensagem_temporaria:
            fonte = pygame.font.Font(None, 36)
            texto = fonte.render(self.mensagem_temporaria["texto"], True, self.mensagem_temporaria["cor"])
            
            bg_rect = texto.get_rect()
            bg_rect.inflate_ip(20, 10)
            bg_rect.center = (tela.get_width() // 2, 100)
            
            bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            bg_surface.fill((0, 0, 0, 180))
            tela.blit(bg_surface, bg_rect)
            
            tela.blit(texto, (bg_rect.centerx - texto.get_width() // 2, 
                             bg_rect.centery - texto.get_height() // 2))

    def verificar_missoes_concluidas(self):
        for npc in self.npcs:
            if npc.missao_ativa and not npc.missao_concluida:
                if self.jogador.inimigos_derrotados_missao >= npc.missao.get("objetivo", 0):
                    self.mostrar_mensagem_temporaria("Missão Concluída! Volte ao NPC para receber sua recompensa.", (0, 255, 0))

    def executar(self):
        while self.ativo:
            eventos = pygame.event.get()
            camera_offset = self.mapa.get_camera_offset() if hasattr(self.mapa, 'get_camera_offset') else (0, 0)
            
            for evento in eventos:
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        self.salvar_jogo()
                        self.ativo = False
                    elif evento.key == pygame.K_SPACE:
                        for npc in self.npcs:
                            if npc.dialogo_ativo:
                                npc.avancar_dialogo()
                    elif evento.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        for npc in self.npcs:
                            if npc.dialogo_ativo:
                                npc.escolher_opcao(evento.key, self.jogador)
                    elif self.jogador.handle_inventario_key(evento.key):
                        pass
                    elif evento.key == pygame.K_x:
                        self.salvar_jogo()
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    if self.jogador.handle_inventario_click(evento.pos):
                        continue
                    
                    npc_clicado = False
                    for npc in self.npcs:
                        if npc.tentar_interagir([evento], self.jogador, camera_offset):
                            npc_clicado = True
                            break
                    
                    if not npc_clicado and evento.button == 1:
                        iniciou = self.jogador.atacar_com_mouse(evento.pos, self.inimigos, camera_offset)
                        if iniciou:
                            criar_particulas(self.jogador.rect.centerx, self.jogador.rect.centery, 
                                           quantidade=4, cor=(255, 255, 100))

            teclas = pygame.key.get_pressed()
            self.jogador.mover(teclas)
            
            # RESTRINGIR MOVIMENTO DO JOGADOR AO MAPA COM COLSIÃO
            if hasattr(self.mapa, 'restringir_movimento'):
                self.jogador.rect = self.mapa.restringir_movimento(self.jogador.rect)

            # NOVO: Verificar teleporte entre mapas
            teleporte = self.mapa.verificar_teleporte(self.jogador.rect)
            if teleporte:
                destino = teleporte["destino"]
                spawn_x, spawn_y = teleporte["spawn"]
                self.carregar_novo_mapa(destino, (spawn_x, spawn_y))

            # ATUALIZAR NPCs
            for npc in self.npcs:
                npc.atualizar(self.jogador)
                npc.verificar_proximidade(self.jogador)
                npc.tentar_interagir(eventos, self.jogador, camera_offset)

            missao_ativa = any(npc.missao_ativa for npc in self.npcs)

            # Atualiza inimigos
            for inimigo in self.inimigos:
                inimigo.mover(self.jogador, self.inimigos, missao_ativa)
                # RESTRINGIR MOVIMENTO DOS INIMIGOS AO MAPA COM COLSIÃO
                if hasattr(self.mapa, 'restringir_movimento'):
                    inimigo.rect = self.mapa.restringir_movimento(inimigo.rect)

            self.jogador.aplicar_ataque(self.inimigos, missao_ativa)

            # verificar missões
            for npc in self.npcs:
                npc.verificar_missao(self.jogador)
                # RESTRINGIR MOVIMENTO DOS NPCS AO MAPA COM COLSIÃO
                if hasattr(self.mapa, 'restringir_movimento'):
                    npc.rect = self.mapa.restringir_movimento(npc.rect)
                
                # REINICIAR INIMIGOS QUANDO MISSÃO É ACEITA NOVAMENTE
                if npc.missao_ativa and not any(inimigo.ativo for inimigo in self.inimigos):
                    self.reiniciar_inimigos()
                    self.mostrar_mensagem_temporaria("Novos inimigos apareceram!", (255, 255, 0))

            self.verificar_missoes_concluidas()

            self.auto_save_timer += 1
            if self.auto_save_timer >= 1800:
                self.salvar_jogo()
                self.auto_save_timer = 0

            self.atualizar_mensagens()

            # DESENHO
            try:
                self.mapa.desenhar(TELA, self.jogador.rect)
            except Exception:
                desenhar_fundo_jogo(TELA)

            for inimigo in self.inimigos:
                if inimigo.ativo:
                    inimigo.desenhar(TELA)

            for npc in self.npcs:
                npc.desenhar(TELA)

            self.jogador.desenhar(TELA, self.mapa)

            for npc in self.npcs:
                npc.desenhar_dialogo(TELA)

            self.jogador.desenhar_hud(TELA)
            self.jogador.desenhar_inventario(TELA)
            self.desenhar_mensagem_temporaria(TELA)

            try:
                atualizar_particulas(TELA)
            except Exception:
                pass

            if not any(npc.dialogo_ativo for npc in self.npcs) and not self.jogador.inventario_visual.show_inventory:
                instrucoes = [
                    "WASD: Mover | Shift: Correr | Clique: Atacar",
                    "E: Interagir | I: Inventário | X: Salvar | ESC: Sair"
                ]
                fonte_pequena = pygame.font.Font(None, 24)
                for i, instrucao in enumerate(instrucoes):
                    texto = fonte_pequena.render(instrucao, True, (200, 200, 200))
                    TELA.blit(texto, (10, ALTURA - 60 + i * 25))

            pygame.display.flip()
            CLOCK.tick(FPS)

    def reiniciar_jogo(self):
        spawn_x = LARGURA // 2
        spawn_y = ALTURA // 2
        
        self.jogador = Jogador(spawn_x, spawn_y, classe=self.jogador.classe)
        self.jogador.set_mapa(self.mapa)
        
        self.reiniciar_inimigos()
        
        for npc in self.npcs:
            npc.missao_ativa = False
            npc.missao_concluida = False
            npc.dialogo_ativo = False
            npc.current_node = npc.root_id

        self.mensagem_temporaria = None
        self.mensagem_timer = 0
