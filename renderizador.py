import pygame

class TileMapRenderer:
    def __init__(self, map_loader, screen):
        self.map_loader = map_loader
        self.screen = screen
        self.camera_x = 0
        self.camera_y = 0
    
    def set_camera_position(self, x, y):
        """Define a posição da câmera"""
        self.camera_x = x
        self.camera_y = y
    
    def render_layer(self, layer_name, offset_x=0, offset_y=0):
        """
        Renderiza uma layer específica do mapa
        """
        layer_data = self.map_loader.get_layer_data(layer_name)
        
        if not layer_data or layer_data['type'] != 'tilelayer':
            return
        
        tile_data = layer_data['data']
        layer_width = layer_data['width']
        layer_height = layer_data['height']
        
        for y in range(layer_height):
            for x in range(layer_width):
                tile_index = y * layer_width + x
                gid = tile_data[tile_index]
                
                # GID 0 significa tile vazio
                if gid == 0:
                    continue
                
                # Encontra o tileset correto para este GID
                tileset, local_id = self.map_loader.get_tileset_by_gid(gid)
                
                if tileset:
                    self._render_tile(tileset, local_id, x, y, offset_x, offset_y)
    
    def _render_tile(self, tileset, local_id, map_x, map_y, offset_x, offset_y):
        """Renderiza um tile individual"""
        tileset_image = tileset['image']
        tile_width = tileset['tilewidth']
        tile_height = tileset['tileheight']
        columns = tileset['columns']
        
        # Calcula a posição do tile no tileset
        tileset_x = (local_id % columns) * tile_width
        tileset_y = (local_id // columns) * tile_height
        
        # Calcula a posição no mapa (com câmera e offset)
        screen_x = map_x * tile_width - self.camera_x + offset_x
        screen_y = map_y * tile_height - self.camera_y + offset_y
        
        # Cria um retângulo para o tile no tileset e na tela
        source_rect = pygame.Rect(tileset_x, tileset_y, tile_width, tile_height)
        dest_rect = pygame.Rect(screen_x, screen_y, tile_width, tile_height)
        
        # Desenha o tile
        self.screen.blit(tileset_image, dest_rect, source_rect)
    
    def render_all_layers(self, offset_x=0, offset_y=0):
        """Renderiza todas as layers visíveis"""
        for layer_name in self.map_loader.layers.keys():
            self.render_layer(layer_name, offset_x, offset_y)
