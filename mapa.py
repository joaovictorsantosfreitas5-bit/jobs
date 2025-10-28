# mapa.py - ATUALIZADO COM SUPORTE A TELEPORTE ENTRE MAPAS
import os
import pygame
import json
import xml.etree.ElementTree as ET

try:
    import pytmx
    from pytmx.util_pygame import load_pygame
    PytmxAvailable = True
except Exception:
    PytmxAvailable = False

from utils import LARGURA, ALTURA, carregar_imagem

class Mapa:
    def __init__(self, nome):
        """
        Carrega mapa com nome (sem extensão). Tenta .tmx -> .tmj -> .json e, por fim, fallback.
        Também processa tilesets .tsx referenciados pelo JSON.
        """
        self.nome = nome
        self.map_dir = os.path.join("mapas")
        # tenta extensões na ordem (adicionado .world)
        candidates = [
            os.path.join(self.map_dir, f"{nome}.world"),
            os.path.join(self.map_dir, f"{nome}.tmx"),
            os.path.join(self.map_dir, f"{nome}.tmj"),
            os.path.join(self.map_dir, f"{nome}.json"),
        ]
        self.tmx_data = None
        self.json_data = None
        self.surface = None
        self.tilesets = []  # lista de dicts com info de tileset e 'image_surface'
        self.tilewidth = 0
        self.tileheight = 0
        self.width = 0
        self.height = 0
        # debug / camera extras
        self.debug = False
        # lista de sub-mapas quando carregamos um .world: dicts com keys file,pos,w,h,status
        self.loaded_maps = []
        # camera smoothing
        self.smooth_camera = True
        self.camera_lerp = 0.15  # 0..1, quanto maior mais rápido segue

        loaded = False
        for path in candidates:
            if os.path.exists(path):
                ext = os.path.splitext(path)[1].lower()
                try:
                    print(f"[MAPA] Tentando carregar mapa: {path}")
                    if ext == ".tmx" and PytmxAvailable:
                        self.tmx_data = load_pygame(path)
                        self.width = self.tmx_data.width
                        self.height = self.tmx_data.height
                        self.tilewidth = self.tmx_data.tilewidth
                        self.tileheight = self.tmx_data.tileheight
                        self._renderizar_mapa_from_tmx()
                        loaded = True
                        print(f"[MAPA] TMX carregado: {path}")
                        break
                    elif ext == ".world":
                        # carregar world (arquivo Tiled world JSON que referencia múltiplos mapas)
                        self._carregar_from_world(path)
                        loaded = True
                        print(f"[MAPA] World carregado: {path}")
                        break
                    elif ext in (".tmj", ".json"):
                        with open(path, "r", encoding="utf-8") as f:
                            self.json_data = json.load(f)
                        self._carregar_from_json(path)
                        loaded = True
                        print(f"[MAPA] JSON (Tiled) carregado: {path}")
                        break
                    else:
                        # se arquivo .tmx mas pytmx não disponível, tenta fallback
                        if ext == ".tmx":
                            print("[MAPA] pytmx não disponível; ignorando TMX.")
                except Exception as e:
                    print(f"[MAPA] Erro ao carregar {path}: {e}")
                    import traceback
                    traceback.print_exc()
                    # tenta próximo candidate
                    continue

        if not loaded:
            print("[MAPA] Nenhum mapa específico encontrado ou carregável — usando fallback.")
            self._criar_fallback()

        # câmera / offsets - MODIFICADO: SEMPRE NO CANTO SUPERIOR ESQUERDO
        self.camera_x = 0
        self.camera_y = 0
        self.limites_mapa = self._calcular_limites()

        # MODIFICADO: Sempre no canto superior esquerdo (sem centralização)
        self.offset_x = 0
        self.offset_y = 0

        print(f"[MAPA] Mapa posicionado no canto superior esquerdo - Tela: {LARGURA}x{ALTURA}, Mapa: {self.surface.get_width()}x{self.surface.get_height()}")

    # -------------------------
    # NOVO: Sistema de Teleporte
    # -------------------------
    def verificar_teleporte(self, jogador_rect):
        """Verifica se o jogador entrou em uma zona de teleporte."""
        if not self.tmx_data or not hasattr(self.tmx_data, "objects"):
            return None

        for obj in self.tmx_data.objects:
            if getattr(obj, "type", None) == "teleport":
                area = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
                if jogador_rect.colliderect(area):
                    destino = obj.properties.get("destino", "")
                    spawn_x = obj.properties.get("spawn_x", 0)
                    spawn_y = obj.properties.get("spawn_y", 0)
                    print(f"🌌 Teleporte ativado → {destino} ({spawn_x}, {spawn_y})")
                    return {"destino": destino, "spawn": (spawn_x, spawn_y)}
        return None


    def _carregar_from_world(self, world_path):
        """
        Carrega um arquivo .world (JSON exportado pelo Tiled) que referencia vários mapas
        e monta uma surface composta posicionando cada sub-mapa de acordo com x/y.
        """
        try:
            with open(world_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            print(f"[MAPA] Erro ao ler .world {world_path}: {e}")
            return

        maps = data.get('maps', [])
        if not maps:
            print(f"[MAPA] .world sem mapas: {world_path}")
            return

        # reset loaded maps registry
        self.loaded_maps = []

        # calcular bounds (os valores em world.json costumam estar em pixels)
        min_x = min((m.get('x', 0) for m in maps))
        min_y = min((m.get('y', 0) for m in maps))
        max_x = max((m.get('x', 0) + m.get('width', 0) for m in maps))
        max_y = max((m.get('y', 0) + m.get('height', 0) for m in maps))

        total_w = max_x - min_x
        total_h = max_y - min_y

        if total_w <= 0 or total_h <= 0:
            print(f"[MAPA] Bounds inválidos no .world: {world_path}")
            return

        # criar surface composta
        self.surface = pygame.Surface((total_w, total_h), pygame.SRCALPHA)
        self.surface.fill((0,0,0,0))

        # carregar e blitar cada mapa referenciado
        chosen_tilew = None
        chosen_tileh = None
        for m in maps:
            fname = m.get('fileName') or m.get('file')
            if not fname:
                continue
            mapa_path = os.path.join(self.map_dir, fname) if not os.path.isabs(fname) else fname
            sub_surf, tw, th = self._load_map_surface_from_path(mapa_path)
            # calcular posição relativa na surface composta (surface_pos)
            surface_x = m.get('x', 0) - min_x
            surface_y = m.get('y', 0) - min_y
            if sub_surf is None:
                msg = f"Falha ao carregar sub-mapa referenciado: {mapa_path}"
                print(f"[MAPA] {msg}")
                self.loaded_maps.append({'file': mapa_path, 'world_pos': (m.get('x', 0), m.get('y', 0)), 'surface_pos': (surface_x, surface_y), 'w': m.get('width', 0), 'h': m.get('height', 0), 'status': 'error', 'msg': msg})
                continue

            # usar primeira tile size encontrada
            if chosen_tilew is None and tw:
                chosen_tilew = tw
            if chosen_tileh is None and th:
                chosen_tileh = th

            x = m.get('x', 0) - min_x
            y = m.get('y', 0) - min_y
            try:
                self.surface.blit(sub_surf, (x, y))
                self.loaded_maps.append({'file': mapa_path, 'world_pos': (m.get('x', 0), m.get('y', 0)), 'surface_pos': (surface_x, surface_y), 'w': sub_surf.get_width(), 'h': sub_surf.get_height(), 'status': 'ok'})
            except Exception as e:
                msg = f"Erro ao blitar sub-mapa {mapa_path} em ({x},{y}): {e}"
                print(f"[MAPA] {msg}")
                self.loaded_maps.append({'file': mapa_path, 'world_pos': (m.get('x', 0), m.get('y', 0)), 'surface_pos': (surface_x, surface_y), 'w': sub_surf.get_width() if sub_surf else 0, 'h': sub_surf.get_height() if sub_surf else 0, 'status': 'error', 'msg': str(e)})

        # definir atributos básicos
        self.tilewidth = chosen_tilew or getattr(self, 'tilewidth', 32)
        self.tileheight = chosen_tileh or getattr(self, 'tileheight', 32)
        self.width = (self.surface.get_width() // self.tilewidth) if self.tilewidth else 0
        self.height = (self.surface.get_height() // self.tileheight) if self.tileheight else 0

        # guardar json do world para referência
        self.json_data = data

    # -------------------------
    # Leitura JSON (Tiled) + TSX - MANTIDO ORIGINAL
    # -------------------------
    def _carregar_from_json(self, json_path):
        """
        Constrói surface a partir do JSON Tiled export (tmj/json).
        Trata tilesets com 'image' ou 'source' (.tsx).
        """
        data = self.json_data
        map_dir = os.path.dirname(json_path)

        self.width = data.get("width", 0)
        self.height = data.get("height", 0)
        self.tilewidth = data.get("tilewidth", 32)
        self.tileheight = data.get("tileheight", 32)

        # Processar tilesets: montar lista com firstgid, imagem, columns, etc.
        self.tilesets = []
        for ts in data.get("tilesets", []):
            ts_info = {
                "firstgid": ts.get("firstgid", 1),
                "name": ts.get("name"),
                "tilewidth": ts.get("tilewidth", self.tilewidth),
                "tileheight": ts.get("tileheight", self.tileheight),
                "spacing": ts.get("spacing", 0),
                "margin": ts.get("margin", 0),
                "columns": ts.get("columns", 0),
                "tilecount": ts.get("tilecount", 0),
                "image": None,
                "imagewidth": None,
                "imageheight": None,
                "image_surface": None,
                "source": ts.get("source")  # possível .tsx
            }

            # Caso tileset venha com imagem embutida no JSON (image property)
            if "image" in ts and ts["image"]:
                image_path = ts["image"]
                # path relativo ao json
                image_full = os.path.join(map_dir, image_path) if not os.path.isabs(image_path) else image_path
                ts_info["image"] = image_full
                ts_info["imagewidth"] = ts.get("imagewidth")
                ts_info["imageheight"] = ts.get("imageheight")
                ts_info["columns"] = ts.get("columns", ts_info["columns"])
                ts_info["image_surface"] = self._carregar_surface_tileset(image_full)
            elif ts.get("source"):
                # source referencia .tsx (XML)
                source = ts["source"]
                tsx_full = os.path.join(map_dir, source) if not os.path.isabs(source) else source
                if os.path.exists(tsx_full):
                    parsed = self._parse_tsx(tsx_full)
                    # parsed: dict com keys image, imagewidth, imageheight, tilewidth, tileheight, columns, spacing, margin
                    image_path = parsed.get("image")
                    if image_path:
                        image_full = os.path.join(os.path.dirname(tsx_full), image_path) if not os.path.isabs(image_path) else image_path
                        ts_info.update({
                            "image": image_full,
                            "imagewidth": parsed.get("imagewidth"),
                            "imageheight": parsed.get("imageheight"),
                            "tilewidth": parsed.get("tilewidth", ts_info["tilewidth"]),
                            "tileheight": parsed.get("tileheight", ts_info["tileheight"]),
                            "columns": parsed.get("columns", ts_info["columns"]),
                            "spacing": parsed.get("spacing", 0),
                            "margin": parsed.get("margin", 0),
                        })
                        ts_info["image_surface"] = self._carregar_surface_tileset(image_full)
                else:
                    print(f"[MAPA] TSX referenciado não encontrado: {tsx_full}")
            else:
                # sem imagem: pode ser tileset interno com tiles individuais; ignoramos por ora (cria placeholder)
                ts_info["image_surface"] = None

            self.tilesets.append(ts_info)

        # Renderizar layers em uma surface grande
        total_w = self.width * self.tilewidth
        total_h = self.height * self.tileheight
        self.surface = pygame.Surface((total_w, total_h), pygame.SRCALPHA)
        self.surface.fill((0,0,0,0))

        for layer in data.get("layers", []):
            typ = layer.get("type")
            visible = layer.get("visible", True)
            if not visible:
                continue
            if typ == "tilelayer":
                self._render_tile_layer_from_json(layer)
            elif typ == "objectgroup":
                # por enquanto não renderizamos objetos estáticos (NPCs / colisões serão lidos por outras partes)
                pass
            elif typ == "imagelayer":
                # se camada for uma image layer, tenta blitar a imagem
                img = layer.get("image")
                if img:
                    img_path = os.path.join(map_dir, img) if not os.path.isabs(img) else img
                    surf = self._carregar_surface_tileset(img_path)
                    if surf:
                        x = layer.get("offsetx", 0)
                        y = layer.get("offsety", 0)
                        self.surface.blit(surf, (x, y))
        # fim carregar JSON

    def _render_tile_layer_from_json(self, layer):
        """Renderiza uma tile layer (JSON) diretamente na self.surface."""
        data = layer.get("data", [])
        layer_width = layer.get("width", self.width)
        layer_height = layer.get("height", self.height)

        for idx, gid in enumerate(data):
            if gid == 0:
                continue
            x = (idx % layer_width) * self.tilewidth
            y = (idx // layer_width) * self.tileheight

            ts, local_id = self._find_tileset_for_gid(gid)
            if not ts:
                # gera placeholder tile caso não encontre tileset
                placeholder = pygame.Surface((self.tilewidth, self.tileheight))
                placeholder.fill((255, 0, 255))
                self.surface.blit(placeholder, (x, y))
                continue

            surf = ts.get("image_surface")
            if not surf:
                # placeholder
                placeholder = pygame.Surface((self.tilewidth, self.tileheight))
                placeholder.fill((150, 150, 150))
                self.surface.blit(placeholder, (x, y))
                continue

            cols = ts.get("columns") or max(1, surf.get_width() // ts["tilewidth"])
            tile_w = ts.get("tilewidth", self.tilewidth)
            tile_h = ts.get("tileheight", self.tileheight)
            spacing = ts.get("spacing", 0)
            margin = ts.get("margin", 0)

            tile_x = margin + (local_id % cols) * (tile_w + spacing)
            tile_y = margin + (local_id // cols) * (tile_h + spacing)

            # corte do tileset
            tile_rect = pygame.Rect(tile_x, tile_y, tile_w, tile_h)
            tile_img = surf.subsurface(tile_rect).copy()
            # se tile_w/h diferente do tilewidth/height do mapa, fazemos scale (raro)
            if tile_w != self.tilewidth or tile_h != self.tileheight:
                tile_img = pygame.transform.scale(tile_img, (self.tilewidth, self.tileheight))
            self.surface.blit(tile_img, (x, y))

    def _find_tileset_for_gid(self, gid):
        """Retorna (tileset_dict, local_id) por ordem inversa de firstgid."""
        # tilesets ordenados por firstgid asc, mas precisamos o maior firstgid <= gid
        chosen = None
        for ts in sorted(self.tilesets, key=lambda t: t["firstgid"]):
            if gid >= ts["firstgid"]:
                chosen = ts
            else:
                break
        if not chosen:
            return None, None
        local_id = gid - chosen["firstgid"]
        return chosen, local_id

    def _parse_tsx(self, tsx_path):
        """
        Lê um arquivo TSX (XML) e retorna um dict com informações (image, imagewidth, imageheight, tilewidth, tileheight, columns, spacing, margin)
        """
        try:
            tree = ET.parse(tsx_path)
            root = tree.getroot()
            tileset = root
            res = {}
            res["tilewidth"] = int(tileset.get("tilewidth", self.tilewidth))
            res["tileheight"] = int(tileset.get("tileheight", self.tileheight))
            res["spacing"] = int(tileset.get("spacing", 0))
            res["margin"] = int(tileset.get("margin", 0))
            # image
            image = tileset.find("image")
            if image is not None:
                res["image"] = image.get("source")
                res["imagewidth"] = int(image.get("width", 0)) if image.get("width") else None
                res["imageheight"] = int(image.get("height", 0)) if image.get("height") else None
            # columns attr
            columns = tileset.get("columns")
            if columns:
                res["columns"] = int(columns)
            else:
                # tenta extrair por tilecount e imagewidth
                res["columns"] = None
            return res
        except Exception as e:
            print(f"[MAPA] Erro ao parsear TSX {tsx_path}: {e}")
            return {}

    def _carregar_surface_tileset(self, image_full):
        """Carrega uma imagem de tileset usando utils.carregar_imagem; retorna Surface ou None"""
        try:
            if not os.path.exists(image_full):
                print(f"[MAPA] Imagem de tileset não encontrada: {image_full}")
                return None
            surf = carregar_imagem(image_full)
            return surf
        except Exception as e:
            print(f"[MAPA] Erro ao carregar imagem de tileset {image_full}: {e}")
            return None

    def _load_map_surface_from_path(self, path):
        """
        Helper que carrega um mapa individual de um path (.tmx/.tmj/.json) e retorna
        (Surface, tilewidth, tileheight). Não inicializa a classe Mapa recursivamente
        para evitar efeitos colaterais.
        """
        if not os.path.exists(path):
            print(f"[MAPA] Arquivo de mapa não encontrado: {path}")
            return None, None, None

        ext = os.path.splitext(path)[1].lower()
        try:
            if ext == '.tmx' and PytmxAvailable:
                tmx = load_pygame(path)
                w = tmx.width * tmx.tilewidth
                h = tmx.height * tmx.tileheight
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                surf.fill((0,0,0,0))
                for layer in tmx.visible_layers:
                    if hasattr(layer, 'data'):
                        for x, y, gid in layer:
                            if not gid:
                                continue
                            tile = tmx.get_tile_image_by_gid(gid)
                            if tile:
                                surf.blit(tile, (x * tmx.tilewidth, y * tmx.tileheight))
                return surf, tmx.tilewidth, tmx.tileheight
            elif ext in ('.tmj', '.json'):
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # basic render similar to _carregar_from_json but limited: only tilelayers and referenced tilesets
                tilew = data.get('tilewidth', 32)
                tileh = data.get('tileheight', 32)
                width = data.get('width', 0)
                height = data.get('height', 0)
                surf = pygame.Surface((width * tilew, height * tileh), pygame.SRCALPHA)
                surf.fill((0,0,0,0))

                # build minimal tileset surfaces map by firstgid
                local_tilesets = []
                map_dir = os.path.dirname(path)
                for ts in data.get('tilesets', []):
                    firstgid = ts.get('firstgid', 1)
                    image = ts.get('image')
                    if not image and ts.get('source'):
                        tsx_full = os.path.join(map_dir, ts.get('source')) if not os.path.isabs(ts.get('source')) else ts.get('source')
                        parsed = self._parse_tsx(tsx_full) if os.path.exists(tsx_full) else {}
                        image = parsed.get('image')
                        if image:
                            image = os.path.join(os.path.dirname(tsx_full), image) if not os.path.isabs(image) else image
                        columns = parsed.get('columns')
                        tilewidth_ts = parsed.get('tilewidth', tilew)
                        tileheight_ts = parsed.get('tileheight', tileh)
                    else:
                        if image:
                            image = os.path.join(map_dir, image) if not os.path.isabs(image) else image
                        columns = ts.get('columns')
                        tilewidth_ts = ts.get('tilewidth', tilew)
                        tileheight_ts = ts.get('tileheight', tileh)

                    img_surf = None
                    if image and os.path.exists(image):
                        img_surf = carregar_imagem(image)
                    local_tilesets.append({'firstgid': firstgid, 'surface': img_surf, 'tilewidth': tilewidth_ts, 'tileheight': tileheight_ts, 'columns': columns or (img_surf.get_width() // tilewidth_ts if img_surf else 0), 'spacing': ts.get('spacing', 0), 'margin': ts.get('margin', 0)})

                for layer in data.get('layers', []):
                    if layer.get('type') != 'tilelayer' or not layer.get('visible', True):
                        continue
                    d = layer.get('data', [])
                    lw = layer.get('width', width)
                    for idx, gid in enumerate(d):
                        if gid == 0:
                            continue
                        x = (idx % lw) * tilew
                        y = (idx // lw) * tileh
                        # find tileset
                        chosen = None
                        for ts in sorted(local_tilesets, key=lambda t: t['firstgid']):
                            if gid >= ts['firstgid']:
                                chosen = ts
                            else:
                                break
                        if not chosen or not chosen['surface']:
                            placeholder = pygame.Surface((tilew, tileh))
                            placeholder.fill((255,0,255))
                            surf.blit(placeholder, (x, y))
                            continue
                        local_id = gid - chosen['firstgid']
                        cols = chosen['columns'] or max(1, chosen['surface'].get_width() // chosen['tilewidth'])
                        tw_ts = chosen['tilewidth']
                        th_ts = chosen['tileheight']
                        spacing = chosen.get('spacing', 0)
                        margin = chosen.get('margin', 0)
                        tx = margin + (local_id % cols) * (tw_ts + spacing)
                        ty = margin + (local_id // cols) * (th_ts + spacing)
                        tile_rect = pygame.Rect(tx, ty, tw_ts, th_ts)
                        try:
                            tile_img = chosen['surface'].subsurface(tile_rect).copy()
                            if tw_ts != tilew or th_ts != tileh:
                                tile_img = pygame.transform.scale(tile_img, (tilew, tileh))
                            surf.blit(tile_img, (x, y))
                        except Exception:
                            placeholder = pygame.Surface((tilew, tileh))
                            placeholder.fill((200,0,200))
                            surf.blit(placeholder, (x, y))
                return surf, tilew, tileh
            else:
                print(f"[MAPA] Extensão de mapa não suportada para load helper: {path}")
                return None, None, None
        except Exception as e:
            print(f"[MAPA] Erro ao carregar mapa (helper) {path}: {e}")
            return None, None, None

    # -------------------------
    # TMX via pytmx (se disponível) - MANTIDO ORIGINAL
    # -------------------------
    def _renderizar_mapa_from_tmx(self):
        """Renderiza um TMX carregado pelo pytmx para uma Surface estática (sem animações)."""
        if not self.tmx_data:
            return
        try:
            w = self.tmx_data.width * self.tmx_data.tilewidth
            h = self.tmx_data.height * self.tmx_data.tileheight
            self.surface = pygame.Surface((w, h), pygame.SRCALPHA)
            self.surface.fill((0,0,0,0))
            # iterar camadas visíveis
            for layer in self.tmx_data.visible_layers:
                if hasattr(layer, "data"):
                    for x, y, gid in layer:
                        if not gid:
                            continue
                        tile = self.tmx_data.get_tile_image_by_gid(gid)
                        if tile:
                            px = x * self.tmx_data.tilewidth
                            py = y * self.tmx_data.tileheight
                            self.surface.blit(tile, (px, py))
            # set atributos
            self.width = self.tmx_data.width
            self.height = self.tmx_data.height
            self.tilewidth = self.tmx_data.tilewidth
            self.tileheight = self.tmx_data.tileheight
        except Exception as e:
            print(f"[MAPA] Erro ao renderizar TMX: {e}")
            import traceback
            traceback.print_exc()
            self._criar_fallback()

    # -------------------------
    # Fallback visual (se nada carregar) - MANTIDO ORIGINAL
    # -------------------------
    def _criar_fallback(self):
        """Surface simples quando não há mapa carregado."""
        largura_mapa, altura_mapa = 2000, 2000
        self.tilewidth = 32
        self.tileheight = 32
        self.width = largura_mapa // self.tilewidth
        self.height = altura_mapa // self.tileheight
        self.surface = pygame.Surface((largura_mapa, altura_mapa))
        # Fundo com gradiente
        for y in range(altura_mapa):
            if y < altura_mapa * 0.7:
                azul_base = 100
                azul_altura = int(azul_base + (y / (altura_mapa * 0.7)) * 80)
                cor = (30, 60, azul_altura)
            else:
                verde_base = 80
                verde_altura = int(verde_base + ((y - altura_mapa * 0.7) / (altura_mapa * 0.3)) * 60)
                cor = (40, verde_altura, 20)
            pygame.draw.line(self.surface, cor, (0, y), (largura_mapa, y))
        self._adicionar_elementos_visuais_fallback()

    def _adicionar_elementos_visuais_fallback(self):
        pygame.draw.rect(self.surface, (120, 100, 80), (300, 400, 400, 50))
        pygame.draw.rect(self.surface, (120, 100, 80), (500, 200, 50, 400))
        vila_x, vila_y = 800, 600
        pygame.draw.rect(self.surface, (150, 120, 90), (vila_x, vila_y, 200, 150))
        pygame.draw.rect(self.surface, (130, 110, 80), (vila_x, vila_y, 200, 150), 3)
        for x in range(100, 1900, 150):
            for y in range(100, 1900, 150):
                if not (vila_x <= x <= vila_x + 200 and vila_y <= y <= vila_y + 150):
                    pygame.draw.rect(self.surface, (80, 50, 30), (x-5, y+20, 10, 25))
                    pygame.draw.circle(self.surface, (30, 90, 40), (x, y), 25)
                    pygame.draw.circle(self.surface, (40, 100, 50), (x, y), 20)
        pygame.draw.ellipse(self.surface, (50, 80, 120), (1200, 300, 150, 80))
        for i in range(5):
            x_pos = 1500 + i * 80
            altura_montanha = 60 + i * 10
            pontos = [(x_pos, 1000), (x_pos + 40, 1000 - altura_montanha), (x_pos + 80, 1000)]
            pygame.draw.polygon(self.surface, (70, 70, 70), pontos)
            pygame.draw.polygon(self.surface, (90, 90, 90), pontos, 2)

    # -------------------------
    # Desenho e câmera - MODIFICADO: SEMPRE NO CANTO SUPERIOR ESQUERDO
    # -------------------------
    def desenhar(self, tela, jogador_rect=None):
        """
        Desenha o mapa: SEMPRE no canto superior esquerdo (sem centralização)
        """
        if self.surface is None:
            tela.fill((0,0,0))
            return

        mapa_largura = self.surface.get_width()
        mapa_altura = self.surface.get_height()

        # MODIFICADO: Sempre usa sistema de câmera que começa no canto superior esquerdo
        self._desenhar_mapa_com_camera(tela, jogador_rect)

    def _desenhar_mapa_centralizado(self, tela):
        """MÉTODO REMOVIDO - não usado mais"""
        pass

    def _desenhar_mapa_com_camera(self, tela, jogador_rect):
        """Sistema de câmera que começa no canto superior esquerdo"""
        if jogador_rect is None:
            # Se não há jogador, mostra início do mapa (canto superior esquerdo)
            jogador_rect = pygame.Rect(0, 0, 1, 1)

        target_x = jogador_rect.centerx - LARGURA // 2
        target_y = jogador_rect.centery - ALTURA // 2

        max_x = max(0, self.surface.get_width() - LARGURA)
        max_y = max(0, self.surface.get_height() - ALTURA)

        # clamp target
        target_x = max(0, min(target_x, max_x))
        target_y = max(0, min(target_y, max_y))

        if getattr(self, 'smooth_camera', False):
            # interpolação simples (lerp)
            self.camera_x = self.camera_x + (target_x - self.camera_x) * self.camera_lerp
            self.camera_y = self.camera_y + (target_y - self.camera_y) * self.camera_lerp
        else:
            self.camera_x = target_x
            self.camera_y = target_y

        # garantir inteiros e limites finais
        self.camera_x = max(0, min(int(self.camera_x), max_x))
        self.camera_y = max(0, min(int(self.camera_y), max_y))

        tela.fill((0,0,0))
        area_visivel = pygame.Rect(self.camera_x, self.camera_y, LARGURA, ALTURA)
        tela.blit(self.surface, (0, 0), area_visivel)

        # debug overlay (mostra sub-mapas e posições)
        if getattr(self, 'debug', False):
            try:
                self.draw_debug_overlay(tela)
            except Exception as e:
                print(f"[MAPA] Erro no debug overlay: {e}")

    def draw_debug_overlay(self, tela):
        """Desenha um painel simples com os sub-mapas carregados e retângulos no mundo para debug."""
        # prepare font
        try:
            if not pygame.font.get_init():
                pygame.font.init()
            font = pygame.font.SysFont(None, 16)
        except Exception:
            font = None

        # panel
        lines = []
        for lm in self.loaded_maps:
            name = os.path.basename(lm.get('file', ''))
            status = lm.get('status', '?')
            wx, wy = lm.get('world_pos', (0,0))
            sw, sh = lm.get('w', 0), lm.get('h', 0)
            lines.append((f"{name} {wx},{wy} {sw}x{sh} [{status}]", status))

        panel_w = 340
        panel_h = 6 + 18 * (len(lines) + 1)
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((0,0,0,150))
        tela.blit(panel, (6,6))

        y = 8
        if font:
            header = font.render(f"MAP DEBUG ({len(lines)})", True, (255,200,0))
            tela.blit(header, (10, y)); y += 18
            for txt, status in lines:
                color = (180,255,180) if status == 'ok' else (255,150,150)
                surf = font.render(txt, True, color)
                tela.blit(surf, (10, y))
                y += 16

        # desenhar retângulos dos sub-mapas na tela (usando surface_pos)
        for lm in self.loaded_maps:
            sp = lm.get('surface_pos')
            if not sp:
                continue
            sx, sy = sp
            w = lm.get('w', 0)
            h = lm.get('h', 0)
            # transformar para coordenadas de tela
            screen_x = sx - int(self.camera_x)
            screen_y = sy - int(self.camera_y)
            rect = pygame.Rect(screen_x, screen_y, w, h)
            try:
                pygame.draw.rect(tela, (255,255,0), rect, 2)
            except Exception:
                pass

    # Camera control helpers
    def toggle_debug(self, enabled=None):
        """Liga/desliga debug overlay. Se enabled for None, alterna o estado."""
        if enabled is None:
            self.debug = not self.debug
        else:
            self.debug = bool(enabled)

    def move_camera(self, dx, dy):
        """Move a câmera por um delta em pixels."""
        max_x = max(0, self.surface.get_width() - LARGURA)
        max_y = max(0, self.surface.get_height() - ALTURA)
        self.camera_x = max(0, min(self.camera_x + dx, max_x))
        self.camera_y = max(0, min(self.camera_y + dy, max_y))

    def set_camera(self, x, y):
        """Define posição absoluta da câmera (em coordenadas do mundo)."""
        max_x = max(0, self.surface.get_width() - LARGURA)
        max_y = max(0, self.surface.get_height() - ALTURA)
        self.camera_x = max(0, min(int(x), max_x))
        self.camera_y = max(0, min(int(y), max_y))

    def aplicar_camera(self, rect):
        """
        Transforma um rect do mundo para tela: aplica offset da câmera
        """
        return rect.move(-self.camera_x, -self.camera_y)

    def mundo_para_tela(self, pos):
        """Converte coordenadas do mundo para coordenadas da tela"""
        x, y = pos
        return (x - self.camera_x, y - self.camera_y)

    def tela_para_mundo(self, pos_tela):
        """Converte coordenadas da tela para coordenadas do mundo"""
        x, y = pos_tela
        return (x + self.camera_x, y + self.camera_y)

    def get_camera_offset(self):
        """Retorna offset da câmera para conversões rápidas"""
        return (-self.camera_x, -self.camera_y)

    def restringir_movimento(self, rect):
        """
        Restringe um rect ao interior do mapa (mantém a posição do jogador dentro dos limites).
        Retorna um novo rect ajustado.
        """
        nw = rect.copy()
        mapa_w = self.surface.get_width() if self.surface else LARGURA
        mapa_h = self.surface.get_height() if self.surface else ALTURA

        # limita centro do jogador para dentro dos limites (assumindo rect com w/h)
        if nw.left < 0: nw.left = 0
        if nw.top < 0: nw.top = 0
        if nw.right > mapa_w: nw.right = mapa_w
        if nw.bottom > mapa_h: nw.bottom = mapa_h
        return nw

    def _calcular_limites(self):
        if self.surface:
            return {'esquerda': 0, 'direita': self.surface.get_width(), 'topo': 0, 'fundo': self.surface.get_height()}
        else:
            return {'esquerda': 0, 'direita': 2000, 'topo': 0, 'fundo': 2000}

    # -------------------------
    # NOVO: Método para obter informações do mapa
    # -------------------------
    def get_info(self):
        """Retorna informações sobre o mapa atual"""
        return {
            'nome': self.nome,
            'largura': self.surface.get_width() if self.surface else 2000,
            'altura': self.surface.get_height() if self.surface else 2000,
            'camera_x': self.camera_x,
            'camera_y': self.camera_y,
            'tipo': 'descentralizado'
        }
