import pygame
import random
import os

# ==========================
# INICIALIZAÇÃO
# ==========================
pygame.init()
try:
    pygame.mixer.init()
except Exception:
    # ambiente sem áudio disponível
    pass

# Tela em fullscreen como você já tinha
TELA = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
LARGURA, ALTURA = TELA.get_size()
CLOCK = pygame.time.Clock()
FPS = 60

# ==========================
# FONTES
# ==========================
try:
    FONTE = pygame.font.Font("assets/fonte_menu.ttf", 40)
    FONTE_TITULO = pygame.font.Font("assets/fonte_menu.ttf", 80)
except Exception:
    FONTE = pygame.font.SysFont("Arial", 40)
    FONTE_TITULO = pygame.font.SysFont("Arial", 80)

# ==========================
# FUNÇÃO DE MÚSICA
# ==========================
def tocar_musica(caminho="assets/musica_menu.mp3", volume=0.5, loop=-1):
    try:
        pygame.mixer.music.load(caminho)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loop)
    except Exception as e:
        print(f"Erro ao tocar música: {e}")

# ==========================
# FUNÇÃO DE CARREGAMENTO DE IMAGENS
# ==========================
def carregar_imagem(caminho, largura=None, altura=None, colorkey=None):
    """
    Carrega imagem e opcionalmente escala para (largura, altura).
    """
    try:
        img = pygame.image.load(caminho).convert_alpha()
    except Exception as e:
        # cria placeholder se não encontrar a imagem
        print(f"Aviso: não foi possível carregar {caminho}: {e}")
        img = pygame.Surface((largura or 32, altura or 32), pygame.SRCALPHA)
        pygame.draw.rect(img, (255, 0, 255), img.get_rect(), 2)
    if largura and altura:
        img = pygame.transform.scale(img, (largura, altura))
    if colorkey is not None:
        img.set_colorkey(colorkey)
    return img

# ==========================
# SPRITESHEET / ANIMAÇÃO
# ==========================
def carregar_spritesheet(caminho, frame_width, frame_height, rows=1, cols=4):
    """
    Carrega um spritesheet e retorna uma lista de listas: linhas -> frames.
    rows: número de linhas (cada linha pode ser uma animação).
    cols: frames por linha.
    frame_width/height: tamanho de cada frame (px).
    """
    sheet = carregar_imagem(caminho)
    frames_por_linha = []
    sheet_w, sheet_h = sheet.get_size()
    for r in range(rows):
        linha = []
        for c in range(cols):
            x = c * frame_width
            y = r * frame_height
            # se o frame estiver fora do sheet, cria placeholder transparente
            if x + frame_width <= sheet_w and y + frame_height <= sheet_h:
                frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                frame.blit(sheet, (0, 0), (x, y, frame_width, frame_height))
            else:
                frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
            linha.append(frame)
        frames_por_linha.append(linha)
    return frames_por_linha

class Animator:
    def __init__(self, frames, fps=8, loop=True):
        """
        frames: lista de pygame.Surface
        fps: frames por segundo da animação (em frames de jogo)
        """
        self.frames = frames
        self.loop = loop
        self.fps = fps
        self.index = 0
        self.timer = 0
        self.ativo = True

    def update(self):
        if not self.ativo or len(self.frames) == 0:
            return
        self.timer += 1
        if self.timer >= max(1, int(FPS / self.fps)):
            self.timer = 0
            self.index += 1
            if self.index >= len(self.frames):
                if self.loop:
                    self.index = 0
                else:
                    self.index = len(self.frames) - 1
                    self.ativo = False

    def get_frame(self):
        if len(self.frames) == 0:
            return None
        return self.frames[self.index]

    def reset(self):
        self.index = 0
        self.timer = 0
        self.ativo = True

# ==========================
# CLASSE BOTÃO (mantida)
# ==========================
class Botao:
    def __init__(self, texto, x, y, largura, altura, cor_normal, cor_hover, acao=None):
        self.texto = texto
        self.rect = pygame.Rect(x, y, largura, altura)
        self.cor_normal = cor_normal
        self.cor_hover = cor_hover
        self.acao = acao

    def desenhar(self, tela):
        mouse_pos = pygame.mouse.get_pos()
        hover = self.rect.collidepoint(mouse_pos)
        cor = self.cor_hover if hover else self.cor_normal

        # Sombra
        sombra = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(sombra, (0, 0, 0, 80), sombra.get_rect(), border_radius=12)
        tela.blit(sombra, (self.rect.x + 4, self.rect.y + 4))

        # Botão
        botao_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(botao_surface, cor, botao_surface.get_rect(), border_radius=12)
        tela.blit(botao_surface, (self.rect.x, self.rect.y))

        # Texto
        cor_principal = (255, 255, 255)
        texto_surface = FONTE.render(self.texto, True, cor_principal)
        tela.blit(texto_surface, (self.rect.x + (self.rect.width - texto_surface.get_width()) // 2,
                                  self.rect.y + (self.rect.height - texto_surface.get_height()) // 2))

    def clicar(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(evento.pos):
            if self.acao:
                self.acao()

# ==========================
# SISTEMA SIMPLES DE PARTÍCULAS (placeholder)
# ==========================
_particulas = []

def criar_particulas(x, y, quantidade=8, cor=(200, 50, 50)):
    for _ in range(quantidade):
        vel = [random.uniform(-2.5, 2.5), random.uniform(-2.5, 2.5)]
        vida = random.randint(18, 38)
        tam = random.randint(2, 5)
        _particulas.append({"pos":[x, y], "vel":vel, "vida":vida, "tam":tam, "cor":cor})

def atualizar_particulas(tela):
    for p in _particulas[:]:
        p["pos"][0] += p["vel"][0]
        p["pos"][1] += p["vel"][1]
        p["vida"] -= 1
        if p["vida"] <= 0:
            _particulas.remove(p)
            continue
        pygame.draw.circle(tela, p["cor"], (int(p["pos"][0]), int(p["pos"][1])), p["tam"])

# ==========================
# SONS SIMPLES (se existir)
# ==========================
def carregar_som(caminho):
    try:
        return pygame.mixer.Sound(caminho)
    except Exception:
        return None
