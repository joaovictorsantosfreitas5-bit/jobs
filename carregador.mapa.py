import xml.etree.ElementTree as ET
import json
import pygame
import os

class TileMapLoader:
    def __init__(self):
        self.tilesets = {}
        self.layers = {}
        self.map_info = {}
    
    def load_map(self, map_file_path):
        """
        Carrega um arquivo de mapa Tiled (.tmx ou .tmj)
        """
        try:
            if map_file_path.endswith('.tmj'):
                return self._load_json_map(map_file_path)
            elif map_file_path.endswith('.tmx'):
                return self._load_xml_map(map_file_path)
            else:
                print("Formato de arquivo não suportado. Use .tmj (JSON) ou .tmx (XML)")
                return None
                
        except Exception as e:
            print(f"Erro ao carregar mapa: {e}")
            return None
    
    def _load_json_map(self, map_file_path):
        """Carrega mapa no formato JSON (.tmj)"""
        with open(map_file_path, 'r', encoding='utf-8') as file:
            map_data = json.load(file)
        
        return self._process_map_data(map_data, os.path.dirname(map_file_path))
    
    def _load_xml_map(self, map_file_path):
        """Carrega mapa no formato XML (.tmx)"""
        tree = ET.parse(map_file_path)
        root = tree.getroot()
        
        # Converte XML para estrutura similar ao JSON
        map_data = {
            'width': int(root.get('width', 0)),
            'height': int(root.get('height', 0)),
            'tilewidth': int(root.get('tilewidth', 0)),
            'tileheight': int(root.get('tileheight', 0)),
            'tilesets': [],
            'layers': []
        }
        
        # Processa tilesets
        for tileset_elem in root.findall('tileset'):
            tileset_data = {
                'firstgid': int(tileset_elem.get('firstgid', 0)),
                'source': tileset_elem.get('source', '')
            }
            map_data['tilesets'].append(tileset_data)
        
        # Processa layers
        for layer_elem in root.findall('layer'):
            layer_data = {
                'name': layer_elem.get('name', ''),
                'width': int(layer_elem.get('width', 0)),
                'height': int(layer_elem.get('height', 0)),
                'data': []
            }
            
            data_elem = layer_elem.find('data')
            if data_elem is not None and data_elem.text:
                # Converte string de dados para lista de inteiros
                layer_data['data'] = [int(x) for x in data_elem.text.replace('\n', '').split(',') if x.strip()]
            
            map_data['layers'].append(layer_data)
        
        return self._process_map_data(map_data, os.path.dirname(map_file_path))
    
    def _process_map_data(self, map_data, base_directory):
        """Processa os dados do mapa independente do formato"""
        self.map_info = {
            'width': map_data.get('width', 0),
            'height': map_data.get('height', 0),
            'tile_width': map_data.get('tilewidth', 0),
            'tile_height': map_data.get('tileheight', 0)
        }
        
        # Carrega tilesets
        self._load_tilesets(map_data.get('tilesets', []), base_directory)
        
        # Carrega layers
        self._load_layers(map_data.get('layers', []))
        
        return self.map_info
    
    def _load_tilesets(self, tilesets_data, base_directory):
        """Carrega os tilesets do mapa"""
        for tileset_data in tilesets_data:
            # Se é uma referência externa (.tsx)
            if 'source' in tileset_data and tileset_data['source']:
                tsx_path = os.path.join(base_directory, tileset_data['source'])
                self._load_tsx_tileset(tsx_path, tileset_data.get('firstgid', 0))
            else:
                # Tileset embutido (menos comum)
                self._load_embedded_tileset(tileset_data, base_directory)
    
    def _load_tsx_tileset(self, tsx_path, firstgid):
        """Carrega um tileset a partir de arquivo .tsx"""
        try:
            tree = ET.parse(tsx_path)
            root = tree.getroot()
            
            tileset_name = root.get('name', 'unknown')
            tile_width = int(root.get('tilewidth', 32))
            tile_height = int(root.get('tileheight', 32))
            tile_count = int(root.get('tilecount', 0))
            columns = int(root.get('columns', 0))
            
            # Encontra a imagem do tileset
            image_elem = root.find('image')
            if image_elem is not None:
                image_source = image_elem.get('source', '')
                image_width = int(image_elem.get('width', 0))
                image_height = int(image_elem.get('height', 0))
                
                # Resolve o caminho da imagem
                tsx_directory = os.path.dirname(tsx_path)
                image_path = os.path.join(tsx_directory, image_source)
                
                # Carrega a imagem
                tileset_image = pygame.image.load(image_path).convert_alpha()
                
                self.tilesets[tileset_name] = {
                    'image': tileset_image,
                    'firstgid': firstgid,
                    'tilewidth': tile_width,
                    'tileheight': tile_height,
                    'tilecount': tile_count,
                    'columns': columns,
                    'image_width': image_width,
                    'image_height': image_height
                }
                print(f"Tileset '{tileset_name}' carregado com sucesso!")
                
        except Exception as e:
            print(f"Erro ao carregar tileset TSX {tsx_path}: {e}")
    
    def _load_embedded_tileset(self, tileset_data, base_directory):
        """Carrega um tileset embutido no arquivo do mapa"""
        # Implementação similar para tilesets embutidos
        pass
    
    def _load_layers(self, layers_data):
        """Carrega as layers/camadas do mapa"""
        for layer_data in layers_data:
            layer_name = layer_data.get('name', f'layer_{len(self.layers)}')
            
            self.layers[layer_name] = {
                'type': 'tilelayer',
                'data': layer_data.get('data', []),
                'width': layer_data.get('width', 0),
                'height': layer_data.get('height', 0),
                'visible': layer_data.get('visible', True)
            }
    
    def get_layer_data(self, layer_name):
        """Retorna os dados de uma layer específica"""
        return self.layers.get(layer_name)
    
    def get_tileset_by_gid(self, gid):
        """Encontra o tileset correto baseado no GID do tile"""
        for tileset_name, tileset in self.tilesets.items():
            firstgid = tileset['firstgid']
            tilecount = tileset['tilecount']
            
            if firstgid <= gid < firstgid + tilecount:
                return tileset, gid - firstgid
        
        return None, 0
