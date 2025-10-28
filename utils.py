
# utils.py - VERSÃO DEFINITIVA CORRIGIDA COM SISTEMA DE CONVERSÃO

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
    pass

# Tela em fullscreen
TELA = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
LARGURA, ALTURA = TELA.get_size()
CLOCK = pygame.time.Clock()
FPS = 60

# ==========================
# PALETA DE CORES
# ==========================
CORES = {
    'PRIMARIA': (57, 255, 20),
    'SECUNDARIA': (139, 69, 19),
    'TERCIARIA': (30, 30, 40),
    'TEXTO': (240, 240, 240),
    'TEXTO_SECUNDARIO': (180, 180, 180),
    'TEXTO_DESTAQUE': (255, 215, 0),
    'TEXTO_PERIGO': (255, 80, 80),
    'TEXTO_SUCESSO': (80, 255, 80),
    'FUNDO_ESCURO': (20, 20, 30, 220),
    'FUNDO_MEDIO': (40, 40, 50, 200),
    'FUNDO_CLARO': (60, 60, 70, 180),
    'BOTAO_NORMAL': (80, 80, 100, 180),
    'BOTAO_HOVER': (100, 100, 120, 200),
    'BOTAO_ACAO': (57, 255, 20, 180),
    'BOTAO_PERIGO': (180, 60, 60, 180),
    'VIDA': (220, 60, 60),
    'STAMINA': (80, 150, 255),
    'EXPERIENCIA': (180, 80, 220),
}

# ==========================
# FONTES
# ==========================
try:
    FONTE_MENU = pygame.font.Font(None, 36)
    FONTE_TITULO = pygame.font.Font(None, 72)
    FONTE_SUBTITULO = pygame.font.Font(None, 28)
    FONTE_PEQUENA = pygame.font.Font(None, 20)
    FONTE_HUD = pygame.font.Font(None, 24)
    FONTE_DIALOGO = pygame.font.Font(None, 20)
    FONTE_INTERFACE = pygame.font.Font(None, 18)
except Exception:
    FONTE_MENU = pygame.font.SysFont("arial", 36, bold=True)
    FONTE_TITULO = pygame.font.SysFont("arial", 72, bold=True)
    FONTE_SUBTITULO = pygame.font.SysFont("arial", 28, bold=True)
    FONTE_PEQUENA = pygame.font.SysFont("arial", 20)
    FONTE_HUD = pygame.font.SysFont("arial", 24, bold=True)
    FONTE_DIALOGO = pygame.font.SysFont("arial", 20)
    FONTE_INTERFACE = pygame.font.SysFont("arial", 18)

FONTE = FONTE_MENU
FONTE_TITULO = FONTE_TITULO

# ==========================
# FUNÇÃO DE MÚSICA
# ==========================
def tocar_musica(caminho="assets/musica_menu.mp3", volume=0.5, loop=-1):
    try:
        if os.path.exists(caminho):
            pygame.mixer.music.load(caminho)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(loop)
            return True
        else:
            print(f"Arquivo de música não encontrado: {caminho}")
            return False
    except Exception as e:
        print(f"Erro ao tocar música: {e}")
        return False

# ==========================
# FUNÇÃO DE CARREGAMENTO DE IMAGENS
# ==========================
def carregar_imagem(caminho, largura=None, altura=None, colorkey=None):
    try:
        if os.path.exists(caminho):
            img = pygame.image.load(caminho).convert_alpha()
        else:
            print(f"Arquivo de imagem não encontrado: {caminho}")
            img = pygame.Surface((largura or 32, altura or 32), pygame.SRCALPHA)
            pygame.draw.rect(img, (255, 0, 255), img.get_rect(), 2)
    except Exception as e:
        print(f"Erro ao carregar imagem {caminho}: {e}")
        img = pygame.Surface((largura or 32, altura or 32), pygame.SRCALPHA)
        pygame.draw.rect(img, (255, 0, 255), img.get_rect(), 2)
    
    if largura and altura:
        img = pygame.transform.scale(img, (largura, altura))
    if colorkey is not None:
        img.set_colorkey(colorkey)
    return img

# ==========================
# SISTEMA DE SPRITESHEET
# ==========================
def carregar_spritesheet_organizado(caminho, config_animacoes):
    """
    Carrega um spritesheet e organiza as animações conforme a configuração.
    """
    try:
        sheet = carregar_imagem(caminho)
        animacoes = {}
        
        print(f"📁 Carregando spritesheet: {caminho}")
        print(f"📊 Dimensões do spritesheet: {sheet.get_width()}x{sheet.get_height()}")
        
        for nome_anim, config in config_animacoes.items():
            linha = config['linha']
            num_frames = config['frames']
            frame_width = config['frame_width']
            frame_height = config['frame_height']
            
            frames = []
            
            print(f"🎞️  Processando animação '{nome_anim}': linha {linha}, {num_frames} frames")
            
            for frame_idx in range(num_frames):
                x = frame_idx * frame_width
                y = linha * frame_height
                
                # Verifica se o frame está dentro dos limites do spritesheet
                if x + frame_width <= sheet.get_width() and y + frame_height <= sheet.get_height():
                    frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                    frame.blit(sheet, (0, 0), (x, y, frame_width, frame_height))
                    frames.append(frame)
                else:
                    # Frame fora dos limites, cria um placeholder
                    print(f"⚠️  Frame {frame_idx} da animação {nome_anim} fora dos limites (x:{x}, y:{y})")
                    placeholder = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                    
                    # Cores diferentes para diferentes tipos de animação
                    if 'attack' in nome_anim:
                        cor = (255, 100, 100, 128)
                    elif 'walk' in nome_anim:
                        cor = (100, 100, 255, 128)
                    elif 'death' in nome_anim:
                        cor = (100, 100, 100, 128)
                    else:
                        cor = (100, 255, 100, 128)
                    
                    pygame.draw.rect(placeholder, cor, (0, 0, frame_width, frame_height))
                    pygame.draw.rect(placeholder, (255, 255, 255), (0, 0, frame_width, frame_height), 2)
                    
                    fonte_info = pygame.font.Font(None, 20)
                    texto = fonte_info.render(f"{nome_anim}_{frame_idx}", True, (255, 255, 255))
                    placeholder.blit(texto, (5, frame_height // 2 - 10))
                    
                    frames.append(placeholder)
            
            animacoes[nome_anim] = frames
            print(f"✅ Animação '{nome_anim}': {len(frames)} frames carregados")
            
        return animacoes
        
    except Exception as e:
        print(f"❌ Erro ao carregar spritesheet {caminho}: {e}")
        # Retorna animações vazias como fallback
        animacoes_fallback = {}
        for nome_anim, config in config_animacoes.items():
            frame_width = config['frame_width']
            frame_height = config['frame_height']
            frames = []
            for i in range(config['frames']):
                frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                
                if 'attack' in nome_anim:
                    cor_base = (200, 50, 50)
                elif 'walk' in nome_anim:
                    cor_base = (50, 50, 200)
                elif 'death' in nome_anim:
                    cor_base = (100, 100, 100)
                else:
                    cor_base = (50, 200, 50)
                
                pygame.draw.rect(frame, cor_base, (0, 0, frame_width, frame_height))
                pygame.draw.rect(frame, (255, 255, 255), (0, 0, frame_width, frame_height), 2)
                
                fonte = pygame.font.Font(None, 16)
                texto = fonte.render(f"{nome_anim[0]}{i}", True, (255, 255, 255))
                frame.blit(texto, (5, 5))
                
                frames.append(frame)
            
            animacoes_fallback[nome_anim] = frames
            print(f"🔄 Fallback criado para animação '{nome_anim}' com {len(frames)} frames")
        
        return animacoes_fallback

class Animator:
    def __init__(self, frames, fps=8, loop=True, nome="Animação"):
        """
        Sistema de animação robusto e flexível.
        """
        self.frames = frames or [self._criar_frame_fallback()]
        self.loop = loop
        self.fps = fps
        self.nome = nome
        self.index = 0
        self.timer = 0
        self.ativo = True
        self.total_frames = len(frames) if frames else 1

    def update(self):
        if not self.ativo or len(self.frames) == 0:
            return
            
        self.timer += 1
        frames_por_segundo = max(1, int(FPS / self.fps))
        
        if self.timer >= frames_por_segundo:
            self.timer = 0
            self.index += 1
            
            if self.index >= len(self.frames):
                if self.loop:
                    self.index = 0
                else:
                    self.index = len(self.frames) - 1
                    self.ativo = False

    def get_frame(self):
        """MÉTODO CORRETO - get_frame()"""
        if not self.frames or len(self.frames) == 0:
            return self._criar_frame_fallback()
        
        if self.index < len(self.frames):
            return self.frames[self.index]
        else:
            return self._criar_frame_fallback()

    def _criar_frame_fallback(self):
        surface = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.rect(surface, (255, 0, 255), (0, 0, 64, 64))
        pygame.draw.rect(surface, (0, 0, 0), (0, 0, 64, 64), 2)
        
        fonte = pygame.font.Font(None, 12)
        texto = fonte.render(self.nome, True, (255, 255, 255))
        surface.blit(texto, (5, 5))
        
        return surface

    def reset(self):
        self.index = 0
        self.timer = 0
        self.ativo = True
        
    def is_finished(self):
        return not self.loop and self.index == len(self.frames) - 1 and not self.ativo

# ==========================
# CLASSE BOTÃO
# ==========================
class Botao:
    def __init__(self, texto, x, y, largura, altura, cor_normal, cor_hover, acao=None, icone=None):
        self.texto = texto
        self.rect = pygame.Rect(x, y, largura, altura)
        self.cor_normal = cor_normal
        self.cor_hover = cor_hover
        self.acao = acao
        self.icone = icone
        self.estado = "normal"
        self.tempo_animacao = 0

    def desenhar(self, tela):
        mouse_pos = pygame.mouse.get_pos()
        hover = self.rect.collidepoint(mouse_pos)
        
        if hover:
            self.estado = "hover"
            self.tempo_animacao = min(self.tempo_animacao + 1, 10)
        else:
            self.estado = "normal"
            self.tempo_animacao = max(self.tempo_animacao - 1, 0)
        
        if self.estado == "hover":
            cor_base = self.cor_hover
        else:
            cor_base = self.cor_normal
        
        # Sombra
        sombra_rect = self.rect.copy()
        sombra_rect.x += 4
        sombra_rect.y += 4
        pygame.draw.rect(tela, (0, 0, 0, 80), sombra_rect, border_radius=12)
        
        # Botão
        pygame.draw.rect(tela, cor_base, self.rect, border_radius=12)
        pygame.draw.rect(tela, (255, 255, 255), self.rect, 2, border_radius=12)
        
        # Texto
        cor_texto = CORES['TEXTO']
        texto_surface = FONTE_MENU.render(self.texto, True, cor_texto)
        
        texto_x = self.rect.x + (self.rect.width - texto_surface.get_width()) // 2
        texto_y = self.rect.y + (self.rect.height - texto_surface.get_height()) // 2
        
        tela.blit(texto_surface, (texto_x, texto_y))

    def clicar(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and self.rect.collidepoint(evento.pos):
            if self.acao:
                self.acao()
            return True
        return False

# ==========================
# SISTEMA DE PARTÍCULAS
# ==========================
_particulas = []

def criar_particulas(x, y, quantidade=8, cor=(200, 50, 50)):
    try:
        for _ in range(quantidade):
            vel = [random.uniform(-2.5, 2.5), random.uniform(-2.5, 2.5)]
            vida = random.randint(18, 38)
            tam = random.randint(2, 5)
            _particulas.append({"pos":[x, y], "vel":vel, "vida":vida, "tam":tam, "cor":cor})
    except Exception as e:
        print(f"Erro ao criar partículas: {e}")

def atualizar_particulas(tela):
    try:
        for p in _particulas[:]:
            p["pos"][0] += p["vel"][0]
            p["pos"][1] += p["vel"][1]
            p["vida"] -= 1
            if p["vida"] <= 0:
                _particulas.remove(p)
                continue
            pygame.draw.circle(tela, p["cor"], (int(p["pos"][0]), int(p["pos"][1])), p["tam"])
    except Exception as e:
        print(f"Erro ao atualizar partículas: {e}")

# ==========================
# SONS
# ==========================
def carregar_som(caminho):
    try:
        if os.path.exists(caminho):
            return pygame.mixer.Sound(caminho)
        else:
            print(f"Arquivo de som não encontrado: {caminho}")
            return None
    except Exception as e:
        print(f"Erro ao carregar som {caminho}: {e}")
        return None

# ==========================
# SISTEMA DE CONVERSÃO COORDENADAS MUNDO/TELA
# ==========================

def world_to_screen(pos, camera_offset):
    """Converte coordenadas do mundo para coordenadas da tela."""
    return (pos[0] - camera_offset[0], pos[1] - camera_offset[1])

def screen_to_world(pos, camera_offset):
    """Converte coordenadas da tela para coordenadas do mundo."""
    return (pos[0] + camera_offset[0], pos[1] + camera_offset[1])

def world_rect_to_screen(rect, camera_offset):
    """Converte um rect do mundo para coordenadas da tela."""
    screen_pos = world_to_screen((rect.x, rect.y), camera_offset)
    return pygame.Rect(screen_pos[0], screen_pos[1], rect.width, rect.height)

def screen_rect_to_world(rect, camera_offset):
    """Converte um rect da tela para coordenadas do mundo."""
    world_pos = screen_to_world((rect.x, rect.y), camera_offset)
    return pygame.Rect(world_pos[0], world_pos[1], rect.width, rect.height)
