import pygame
import npc

class Feudo:
    def __init__(self, nome):
        self.nome = nome
        self.npcs = []
        self.npcs_visuais = []
    
    def adicionar_npc(self, npc):
        """Adiciona um NPC ao feudo"""
        if isinstance(npc, NPC):
            self.npcs.append(npc)
            print(f"{npc.nome} foi adicionado ao feudo {self.nome}.")  # CORREÇÃO: removido parêntese extra
        else:
            print("Erro: objeto não é um NPC válido")
    
    def carregar_npcs_visuais(self):
        """Prepara os NPCs para renderização"""
        self.npcs_visuais = []
        for npc in self.npcs:
            self.npcs_visuais.append({
                "npc": npc,
                "sprite": npc.imagem,
                "rect": npc.rect
            })
        print(f"Carregados {len(self.npcs_visuais)} NPCs visuais no feudo {self.nome}")
    
    def remover_npc(self, nome_npc):
        """Remove um NPC pelo nome"""
        for i, npc in enumerate(self.npcs):
            if npc.nome == nome_npc:
                self.npcs.pop(i)
                print(f"{nome_npc} foi removido do feudo {self.nome}")
                self.carregar_npcs_visuais()  # Atualiza a lista visual
                return True
        print(f"NPC {nome_npc} não encontrado no feudo {self.nome}")
        return False
    
    def listar_npcs(self):
        """Lista todos os NPCs do feudo"""
        print(f"NPCs no feudo {self.nome}:")
        for npc in self.npcs:
            print(f"  - {npc.nome} (Pos: {npc.rect.x}, {npc.rect.y})")
    
    def atualizar_npcs(self, jogador, teclas):
        """Atualiza todos os NPCs do feudo"""
        for npc in self.npcs:
            npc.interagir(jogador, teclas)
    
    def desenhar_npcs(self, tela):
        """Desenha todos os NPCs do feudo"""
        for npc in self.npcs:
            npc.desenhar(tela)
    
    def desenhar_dialogos(self, tela):
        """Desenha os diálogos dos NPCs que estão interagindo"""
        for npc in self.npcs:
            if npc.dialogo_ativo:
                npc.desenhar_dialogo(tela)

# Exemplo de uso para testar
if __name__ == "__main__":
    # Teste básico da classe
    pygame.init()
    
    # Cria um feudo
    meu_feudo = Feudo("Feudo do Norte")
    
    # Cria alguns NPCs de teste
    npc1 = NPC("Mercedes", 100, 100, ["Olá, viajante!"])
    npc2 = NPC("Lucas", 200, 150, ["Bem-vindo ao nosso feudo!"])
    
    # Adiciona NPCs ao feudo
    meu_feudo.adicionar_npc(npc1)
    meu_feudo.adicionar_npc(npc2)
    
    # Lista NPCs
    meu_feudo.listar_npcs()})  
