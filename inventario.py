# inventario.py - VERSÃO DEFINITIVA
import pygame
from utils import carregar_imagem, FONTE, criar_particulas

class Item:
    def __init__(self, nome, descricao, imagem_path=None):
        self.nome = nome
        self.descricao = descricao
        if imagem_path:
            try:
                self.imagem = carregar_imagem(imagem_path, 48, 48)
            except Exception:
                self.imagem = pygame.Surface((48,48), pygame.SRCALPHA)
                pygame.draw.rect(self.imagem, (100,100,100), (0,0,48,48), 2)
        else:
            self.imagem = pygame.Surface((48, 48), pygame.SRCALPHA)
            pygame.draw.rect(self.imagem, (100, 100, 100), (0, 0, 48, 48), 2)

class InventarioVisual:
    def __init__(self, personagem):
        self.personagem = personagem
        self.show_inventory = False
        self.mensagem_item = None
        self.mensagem_timer = 0

        try:
            self.inv_bg = carregar_imagem("assets/inventario_bg.png", 600, 400)
        except:
            self.inv_bg = pygame.Surface((600,400))
            self.inv_bg.fill((30,30,50))
            pygame.draw.rect(self.inv_bg, (100,100,150), self.inv_bg.get_rect(), 4)

        try:
            self.slot_img = carregar_imagem("assets/slot.png", 60, 60)
        except:
            self.slot_img = pygame.Surface((60,60))
            self.slot_img.fill((80,80,100))
            pygame.draw.rect(self.slot_img, (150,150,180), self.slot_img.get_rect(), 2)

        self.rows = 5
        self.cols = 8
        self.slot_size = 60
        self.margin = 6
        self.start_x = (1280 - (self.cols * (self.slot_size + self.margin))) // 2
        self.start_y = (720 - (self.rows * (self.slot_size + self.margin))) // 2

    def handle_key(self, key):
        if key == pygame.K_i:
            self.show_inventory = not self.show_inventory
            return True
        return False

    def handle_click(self, pos):
        if not self.show_inventory:
            return False
        for idx, rect in enumerate(self.get_slot_rects()):
            if rect.collidepoint(pos):
                item = self.personagem.inventario[idx]
                if item:
                    used = self.personagem.usar_item_slot(idx)
                    if used:
                        # Efeito visual e feedback
                        self.mostrar_mensagem_item(f"Usado: {item.nome}", (0, 255, 0))
                        criar_particulas(rect.centerx, rect.centery, quantidade=6, cor=(0, 255, 100))
                        return True
                    else:
                        self.mostrar_mensagem_item(f"Equipado: {item.nome}", (255, 215, 0))
                        criar_particulas(rect.centerx, rect.centery, quantidade=6, cor=(255, 215, 0))
                        return True
                else:
                    self.mostrar_mensagem_item("Slot vazio", (150, 150, 150))
                    return True
        return False

    def mostrar_mensagem_item(self, mensagem, cor):
        self.mensagem_item = {"texto": mensagem, "cor": cor}
        self.mensagem_timer = 90

    def atualizar_mensagem(self):
        if self.mensagem_timer > 0:
            self.mensagem_timer -= 1
            if self.mensagem_timer <= 0:
                self.mensagem_item = None

    def get_slot_rects(self):
        rects = []
        for row in range(self.rows):
            for col in range(self.cols):
                x = self.start_x + col * (self.slot_size + self.margin)
                y = self.start_y + row * (self.slot_size + self.margin)
                rects.append(pygame.Rect(x, y, self.slot_size, self.slot_size))
        return rects

    def desenhar(self, surf):
        """MÉTODO CORRETO: desenhar"""
        if not self.show_inventory:
            return
        
        self.atualizar_mensagem()
        
        bg_rect = self.inv_bg.get_rect(center=(surf.get_width()//2, surf.get_height()//2))
        surf.blit(self.inv_bg, bg_rect)
        titulo = FONTE.render("INVENTÁRIO", True, (255,255,255))
        surf.blit(titulo, (bg_rect.centerx - titulo.get_width()//2, bg_rect.y + 14))

        # Desenhar slots e itens
        for idx, rect in enumerate(self.get_slot_rects()):
            surf.blit(self.slot_img, rect)
            item = self.personagem.inventario[idx]
            if item:
                item_rect = item.imagem.get_rect(center=rect.center)
                surf.blit(item.imagem, item_rect)

        # Desenhar mensagem de item se existir
        if self.mensagem_item:
            alpha = min(255, self.mensagem_timer * 3)
            msg_surface = FONTE.render(self.mensagem_item["texto"], True, self.mensagem_item["cor"])
            msg_surface.set_alpha(alpha)
            surf.blit(msg_surface, (bg_rect.centerx - msg_surface.get_width()//2, bg_rect.y - 40))

        # Instruções
        instrucao = FONTE.render("Pressione I para fechar. Clique em um item para usar/equipar.", True, (200,200,200))
        surf.blit(instrucao, (bg_rect.centerx - instrucao.get_width()//2, bg_rect.bottom - 36))
