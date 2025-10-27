from utils import *
import pygame

class NPC:
    def __init__(self, nome, x, y, mensagens, missao=None, imagem_path="assets/npc.png", opcoes=None):
        # CORREÇÃO: Adicionado nome e tratamento de erro na imagem
        self.nome = nome
        
        try:
            self.imagem = carregar_imagem(imagem_path, 50, 50)
        except Exception as e:
            print(f"AVISO: Não foi possível carregar imagem do NPC {nome}: {e}")
            # Fallback: criar NPC básico
            self.imagem = pygame.Surface((50, 50), pygame.SRCALPHA)
            pygame.draw.rect(self.imagem, (0, 100, 200), (0, 0, 50, 50))
            pygame.draw.circle(self.imagem, (150, 200, 255), (25, 25), 20)
        
        self.rect = self.imagem.get_rect(center=(x, y))
        self.mensagens = mensagens if isinstance(mensagens, list) else [str(mensagens)]
        self.dialogo_index = 0
        self.dialogo_ativo = False
        self.missao = missao
        self.missao_completa = False
        self.opcoes = opcoes or []
        self.ultima_interacao = 0
        self.interagindo = False

    def desenhar(self, tela):
        """Desenha o NPC na tela"""
        tela.blit(self.imagem, self.rect)

    def interagir(self, jogador, teclas=None):
        """CORREÇÃO: Lógica de interação melhorada"""
        # Calcula distância até o jogador
        distancia = ((self.rect.centerx - jogador.rect.centerx) ** 2 + 
                    (self.rect.centery - jogador.rect.centery) ** 2) ** 0.5
        
        # Mostra prompt de interação se próximo
        if distancia < 60 and not self.dialogo_ativo:
            try:
                from __main__ import TELA, FONTE  # Importa do main
                texto = FONTE.render("Pressione E para falar", True, (255, 255, 255))
                TELA.blit(texto, (self.rect.x - 50, self.rect.y - 40))
            except:
                # Fallback se não conseguir importar
                fonte = pygame.font.Font(None, 24)
                texto = fonte.render("Pressione E para falar", True, (255, 255, 255))
                tela.blit(texto, (self.rect.x - 50, self.rect.y - 40))
            
            # Inicia diálogo ao pressionar E
            if teclas and teclas[pygame.K_e]:
                if self.ultima_interacao <= 0:
                    self.iniciar_dialogo()
        
        # Cooldown para evitar interação repetida
        if self.ultima_interacao > 0:
            self.ultima_interacao -= 1

    def iniciar_dialogo(self):
        """CORREÇÃO: Inicia o diálogo com verificações"""
        self.dialogo_ativo = True
        self.dialogo_index = 0
        self.ultima_interacao = 30  # Cooldown de ~0.5 segundos
        
        # Verifica se missão foi completada
        if self.missao and self.missao_completa:
            self.mensagens = ["Obrigado novamente pela ajuda!"]
        elif self.missao and not self.missao_completa:
            # Verifica se jogador já completou a missão
            self.verificar_missao(jogador=None, forcar_check=False)

    def avancar_dialogo(self):
        """Avança para a próxima mensagem do diálogo"""
        self.dialogo_index += 1
        if self.dialogo_index >= len(self.mensagens):
            self.finalizar_dialogo()

    def finalizar_dialogo(self):
        """Finaliza o diálogo"""
        self.dialogo_index = 0
        self.dialogo_ativo = False
        self.interagindo = False

    def escolher_opcao(self, key, jogador):
        """CORREÇÃO: Sistema de opções mais robusto"""
        if not self.dialogo_ativo or not self.opcoes:
            return
            
        if key == pygame.K_1 and len(self.opcoes) >= 1:
            if self.missao and not self.missao_completa:
                self.mensagens = ["Obrigado por aceitar a missão!", "Derrote os inimigos e volte até mim."]
                self.missao["aceita"] = True
            self.finalizar_dialogo()
            
        elif key == pygame.K_2 and len(self.opcoes) >= 2:
            self.mensagens = ["Ah, que pena...", "Talvez depois você mude de ideia."]
            self.finalizar_dialogo()
            
        elif key == pygame.K_3 and len(self.opcoes) >= 3:
            self.mensagens = ["Dica: tente atrair inimigos um a um para não ser sobrecarregado."]
            # Permanece no diálogo para mais interação

    def verificar_missao(self, jogador, forcar_check=True):
        """CORREÇÃO: Verificação de missão com tratamento de erro"""
        if not self.missao or self.missao_completa:
            return False
            
        # Verifica se a missão foi completada
        objetivo = self.missao.get("objetivo", 0)
        missao_aceita = self.missao.get("aceita", False)
        
        if jogador and hasattr(jogador, 'inimigos_derrotados'):
            if jogador.inimigos_derrotados >= objetivo and missao_aceita:
                self.missao_completa = True
                recompensa_xp = self.missao.get("recompensa_xp", 30)
                recompensa_moedas = self.missao.get("recompensa_moedas", 20)
                recompensa_item = self.missao.get("recompensa_item", None)
                
                # Aplica recompensas
                if hasattr(jogador, 'ganhar_experiencia'):
                    jogador.ganhar_experiencia(recompensa_xp)
                elif hasattr(jogador, 'add_xp'):
                    jogador.add_xp(recompensa_xp)
                elif hasattr(jogador, 'experiencia'):
                    jogador.experiencia += recompensa_xp
                    
                if hasattr(jogador, 'moedas'):
                    jogador.moedas += recompensa_moedas
                
                # Item de recompensa
                if recompensa_item and hasattr(jogador, 'inventario'):
                    # Tenta adicionar ao inventário
                    for i, slot in enumerate(jogador.inventario):
                        if slot is None:
                            jogador.inventario[i] = recompensa_item
                            break
                
                self.mensagens = [
                    "Incrível! Você completou minha missão!",
                    f"Recompensa: {recompensa_xp} XP, {recompensa_moedas} moedas"
                ]
                if recompensa_item:
                    self.mensagens.append(f"Item: {recompensa_item.nome}")
                
                if forcar_check:
                    self.dialogo_ativo = True
                    self.dialogo_index = 0
                
                return True
        
        return False

    def desenhar_dialogo(self, tela):
        """CORREÇÃO: Diálogo com layout melhorado"""
        if not self.dialogo_ativo:
            return
            
        try:
            from __main__ import LARGURA, ALTURA, FONTE
        except:
            # Fallback se não conseguir importar
            LARGURA, ALTURA = 800, 600
            FONTE = pygame.font.Font(None, 24)

        # Caixa de diálogo
        caixa_largura = 700
        caixa_altura = 180
        caixa = pygame.Surface((caixa_largura, caixa_altura), pygame.SRCALPHA)
        caixa.fill((30, 30, 30, 230))  # Fundo semi-transparente
        pygame.draw.rect(caixa, (255, 255, 255), caixa.get_rect(), 3, border_radius=12)
        
        # Posiciona a caixa
        pos_x = LARGURA // 2 - caixa_largura // 2
        pos_y = ALTURA - caixa_altura - 20
        tela.blit(caixa, (pos_x, pos_y))

        # Nome do NPC
        nome_texto = FONTE.render(f"{self.nome}:", True, (255, 200, 50))
        tela.blit(nome_texto, (pos_x + 20, pos_y + 15))

        # Mensagem atual
        if self.dialogo_index < len(self.mensagens):
            mensagem = self.mensagens[self.dialogo_index]
            # Quebra de linha se necessário
            if len(mensagem) > 60:
                palavras = mensagem.split(' ')
                linhas = []
                linha_atual = ""
                for palavra in palavras:
                    if len(linha_atual + palavra) < 60:
                        linha_atual += palavra + " "
                    else:
                        linhas.append(linha_atual)
                        linha_atual = palavra + " "
                linhas.append(linha_atual)
                
                for i, linha in enumerate(linhas):
                    texto_linha = FONTE.render(linha.strip(), True, (255, 255, 255))
                    tela.blit(texto_linha, (pos_x + 20, pos_y + 50 + i * 30))
            else:
                texto = FONTE.render(mensagem, True, (255, 255, 255))
                tela.blit(texto, (pos_x + 20, pos_y + 50))

        # Opções de diálogo
        if self.opcoes and self.dialogo_index == len(self.mensagens) - 1:
            for i, opcao in enumerate(self.opcoes):
                opcao_texto = FONTE.render(f"[{i+1}] {opcao}", True, (200, 200, 50))
                tela.blit(opcao_texto, (pos_x + 40, pos_y + 120 + i * 25))

        # Instrução para continuar
        if not self.opcoes or self.dialogo_index < len(self.mensagens) - 1:
            continuar_texto = FONTE.render("Pressione ESPAÇO para continuar", True, (180, 180, 180))
            tela.blit(continuar_texto, (pos_x + caixa_largura - continuar_texto.get_width() - 20, 
                                      pos_y + caixa_altura - 30))

    # NOVO: Método para criar NPCs pré-configurados
    @classmethod
    def criar_ferreiro(cls, x, y):
        return cls(
            nome="Ferreiro Rogério",
            x=x, y=y,
            mensagens=[
                "Olá aventureiro! Preciso de ajuda.",
                "Ratões infestaram minha forja. Pode me ajudar?",
                "Derrote 5 ratões e eu te recompensarei!"
            ],
            missao={
                "objetivo": 5,
                "recompensa_xp": 50,
                "recompensa_moedas": 30,
                "aceita": False
            },
            opcoes=["Aceitar missão", "Recusar", "Pedir dicas"]
        )

    @classmethod
    def criar_curandeira(cls, x, y):
        return cls(
            nome="Curandeira Elara",
            x=x, y=y,
            mensagens=[
                "Saudações, viajante. As ervas medicinais estão escassas.",
                "Traga-me 3 ervas brilhantes da floresta."
            ],
            missao={
                "objetivo": 3,  # Isso precisaria de um sistema de coleta
                "recompensa_xp": 40,
                "recompensa_moedas": 25,
                "aceita": False
            },
            opcoes=["Aceitar tarefa", "Voltar depois"]
        )
