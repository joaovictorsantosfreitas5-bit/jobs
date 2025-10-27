import pygame

class MapaFeudo:
    def __init__(self, caminho_imagem):
        self.imagem = pygame.image.load(caminho_imagem).convert()
        self.rect = self.imagem.get_rect()
        self.camera = pygame.Rect(0, 0, 800, 600)
        self.colisoes = [
            pygame.Rect(0, 0, self.rect.width, 20),
            pygame.Rect(0, self.rect.height-20, self.rect.width, 20),
            pygame.Rect(0, 0, 20, self.rect.height),
        ]
        self.zona_saida = pygame.Rect(self.rect.width - 100, 400, 100, 200)

    def verificar_saida(self, player_rect):
        return player_rect.colliderect(self.zona_saida)

    def atualizar_camera(self, player_rect):
        self.camera.center = player_rect.center
        self.camera.clamp_ip(self.rect)

    def desenhar(self, tela):
        tela.blit(self.imagem, (0 - self.camera.x, 0 - self.camera.y))
