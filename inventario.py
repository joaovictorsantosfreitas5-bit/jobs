import pygame
from utils import carregar_imagem, FONTE

class Item:
    def __init__(self, nome, descricao, imagem_path=None):
        self.nome = nome
        self.descricao = descricao
        if imagem_path:
            self.imagem = carregar_imagem(imagem_path, 48, 48)
        else:
            # Placeholder se não tiver imagem
            self.imagem = pygame.Surface((48, 48), pygame.SRCALPHA)
            pygame.draw.rect(self.imagem, (100, 100, 100), (0, 0, 48, 48), 2)

class InventarioVisual:
    def __init__(self, personagem):
        self.personagem = personagem
        self.show_inventory = False
        
        # Carregar imagens dos assets
        try:
            self.inv_bg = carregar_imagem("assets/inventario_bg.png", 600, 400)
        except:
            # Criar background placeholder
            self.inv_bg = pygame.Surface((600, 400))
            self.inv_bg.fill((30, 30, 50))
            pygame.draw.rect(self.inv_bg, (100, 100, 150), self.inv_bg.get_rect(), 4)
        
        try:
            self.slot_img = carregar_imagem("assets/slot.png", 60, 60)
        except:
            # Criar slot placeholder
            self.slot_img = pygame.Surface((60, 60))
            self.slot_img.fill((80, 80, 100))
            pygame.draw.rect(self.slot_img, (150, 150, 180), self.slot_img.get_rect(), 2)

        # Layout do inventário
        self.rows = 5
        self.cols = 8
        self.slot_size = 60
        self.margin = 5
        self.start_x = (1280 - (self.cols * (self.slot_size + self.margin))) // 2
        self.start_y = (720 - (self.rows * (self.slot_size + self.margin))) // 2

    def handle_key(self, key):
        if key == pygame.K_i:
            self.show_inventory = not self.show_inventory
            return True
        return False

    def handle_click(self, pos):
        if self.show_inventory:
            for idx, rect in enumerate(self.get_slot_rects()):
                if rect.collidepoint(pos):
                    item = self.personagem.inventario[idx]
                    if item:
                        print(f"Clicou no item: {item.nome} - {item.descricao}")
                        # Aqui você pode adicionar lógica de usar item
                    else:
                        print("Slot vazio!")
                    return True
        return False

    def get_slot_rects(self):
        rects = []
        for row in range(self.rows):
            for col in range(self.cols):
                x = self.start_x + col * (self.slot_size + self.margin)
                y = self.start_y + row * (self.slot_size + self.margin)
                rects.append(pygame.Rect(x, y, self.slot_size, self.slot_size))
        return rects

    def draw(self, surf):
        if not self.show_inventory:
            return

        # Desenhar background do inventário
        bg_rect = self.inv_bg.get_rect(center=(surf.get_width()//2, surf.get_height()//2))
        surf.blit(self.inv_bg, bg_rect)

        # Desenhar título
        titulo = FONTE.render("INVENTÁRIO", True, (255, 255, 255))
        surf.blit(titulo, (bg_rect.centerx - titulo.get_width()//2, bg_rect.y + 20))

        # Desenhar slots e itens
        for idx, rect in enumerate(self.get_slot_rects()):
            surf.blit(self.slot_img, rect)
            item = self.personagem.inventario[idx]
            if item:
                # Centralizar a imagem do item no slot
                item_rect = item.imagem.get_rect(center=rect.center)
                surf.blit(item.imagem, item_rect)

        # Instrução para fechar
        instrucao = FONTE.render("Pressione I para fechar o inventário", True, (200, 200, 200))
        surf.blit(instrucao, (bg_rect.centerx - instrucao.get_width()//2, bg_rect.bottom - 40))
