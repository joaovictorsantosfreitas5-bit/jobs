import pygame
import sys
import Jogador
import Mapa_feudo
import feudo
import npc

# Inicialização do Pygame
pygame.init()
LARGURA, ALTURA = 800, 600
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("RPG Medieval")
clock = pygame.time.Clock()
FONTE = pygame.font.Font(None, 36)  # Adiciona fonte global

def main():
    # --- Criando Feudo e NPCs ---
    feudo_inicial = Feudo("Feudo Inicial")
    npc1 = Npc("Camponês João", "assets/npc.png", x=500, y=300, dialogos=["Oi, pode me ajudar?"])
    npc2 = Npc("Camponês Maria", "assets/npc.png", x=600, y=350)
    feudo_inicial.adicionar_npc(npc1)
    feudo_inicial.adicionar_npc(npc2)
    feudo_inicial.carregar_npcs_visuais()

    # --- Mapa e personagem ---
    mapa_atual = MapaFeudo("mapas/feudo_inicial.png")
    
    # CORREÇÃO: Personagem com parâmetros corretos
    personagem = Personagem(x=400, y=500, nome="Aiden", imagem_path="assets/jogador_sprites.png")

    # Variáveis de controle
    rodando = True
    inventario_aberto = False

    while rodando:
        dt = clock.tick(60) / 1000
        
        # --- Tratamento de Eventos ---
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            
            # Teclado - Inventário
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_i:
                    inventario_aberto = not inventario_aberto
                elif evento.key == pygame.K_e:
                    # Interação com NPCs quando inventário fechado
                    if not inventario_aberto:
                        for npc_vis in feudo_inicial.npcs_visuais:
                            if personagem.rect.colliderect(npc_vis["rect"]):
                                print(f"Interagindo com {npc_vis['npc'].nome}")
                                # Aqui você pode chamar um sistema de diálogo
                
                # Inventário aberto - passa teclas para o inventário
                elif inventario_aberto:
                    personagem.handle_inventario_key(evento.key)
            
            # Mouse - Inventário
            elif evento.type == pygame.MOUSEBUTTONDOWN and inventario_aberto:
                personagem.handle_inventario_click(evento.pos)

        # --- Atualização ---
        if not inventario_aberto:
            # Movimento apenas quando inventário fechado
            teclas = pygame.key.get_pressed()
            personagem.mover(teclas)
            
            # Ataque com espaço
            if teclas[pygame.K_SPACE]:
                personagem.iniciar_ataque()
            
            # Aplica ataque aos inimigos (se houver)
            # personagem.aplicar_ataque(inimigos)  # Descomente quando tiver inimigos

        # Verifica saída do mapa
        if hasattr(mapa_atual, 'verificar_saida') and mapa_atual.verificar_saida(personagem.rect):
            mapa_atual = MapaFeudo("mapas/floresta1.png")
            personagem.rect.topleft = (100, 100)

        # Atualiza camera do mapa (se existir)
        if hasattr(mapa_atual, 'atualizar_camera'):
            mapa_atual.atualizar_camera(personagem.rect)

        # --- Renderização ---
        TELA.fill((0, 0, 0))  # Limpa a tela com preto
        
        # Desenha mapa
        if hasattr(mapa_atual, 'desenhar'):
            mapa_atual.desenhar(TELA)
        else:
            # Fallback: fundo simples
            TELA.fill((50, 120, 80))  # Cor de grama

        # Desenha personagem
        personagem.desenhar(TELA)

        # Desenha NPCs
        for npc_vis in feudo_inicial.npcs_visuais:
            TELA.blit(npc_vis["sprite"], 
                     (npc_vis["rect"].x - (mapa_atual.camera.x if hasattr(mapa_atual, 'camera') else 0),
                      npc_vis["rect"].y - (mapa_atual.camera.y if hasattr(mapa_atual, 'camera') else 0)))
            
            # Interação com NPCs
            if personagem.rect.colliderect(npc_vis["rect"]):
                fonte = pygame.font.Font(None, 24)
                texto = fonte.render(f"Fale com {npc_vis['npc'].nome} [E]", True, (255, 255, 0))
                TELA.blit(texto, (personagem.rect.x, personagem.rect.y - 40))

        # Desenha HUD
        personagem.desenhar_hud(TELA)

        # Desenha inventário se aberto
        if inventario_aberto:
            # Fundo semi-transparente
            s = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            s.fill((0, 0, 0, 180))
            TELA.blit(s, (0, 0))
            
            personagem.desenhar_inventario(TELA)
            
            # Texto de fechar inventário
            texto_fechar = FONTE.render("Pressione I para fechar inventário", True, (255, 255, 255))
            TELA.blit(texto_fechar, (LARGURA//2 - texto_fechar.get_width()//2, ALTURA - 40))

        # --- Atualiza Display ---
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
