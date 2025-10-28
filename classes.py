# classes.py - NOVO ARQUIVO
class SistemaClasses:
    @staticmethod
    def obter_atributos_classe(classe):
        """Retorna os atributos base para cada classe"""
        
        classes_config = {
            "Mercenário": {
                "vida_base": 110,
                "stamina_base": 90,
                "dano_base": 35,
                "defesa_base": 3,
                "velocidade_base": 5,
                "descricao": "Guerreiro versátil e equilibrado",
                "cor": (100, 100, 200)  # Azul
            },
            "Clérigo": {
                "vida_base": 90,
                "stamina_base": 80,
                "dano_base": 25,
                "defesa_base": 4,
                "velocidade_base": 4,
                "descricao": "Curandeiro sagrado com poderes divinos",
                "cor": (255, 255, 100)  # Amarelo
            },
            "Cavaleiro": {
                "vida_base": 130,
                "stamina_base": 70,
                "dano_base": 32,
                "defesa_base": 8,
                "velocidade_base": 4,
                "descricao": "Tanque pesado com alta defesa",
                "cor": (200, 200, 200)  # Prata
            },
            "Assassino": {
                "vida_base": 80,
                "stamina_base": 120,
                "dano_base": 45,
                "defesa_base": 1,
                "velocidade_base": 7,
                "descricao": "Ágil e letal com ataques rápidos",
                "cor": (150, 50, 150)  # Roxo
            },
            "Feiticeiro": {
                "vida_base": 70,
                "stamina_base": 150,
                "dano_base": 40,
                "defesa_base": 0,
                "velocidade_base": 5,
                "descricao": "Mago poderoso com habilidades mágicas",
                "cor": (50, 150, 255)  # Azul claro
            },
            "Bárbaro": {
                "vida_base": 150,
                "stamina_base": 100,
                "dano_base": 38,
                "defesa_base": 2,
                "velocidade_base": 5,
                "descricao": "Berserker com força bruta e alta vida",
                "cor": (200, 50, 50)  # Vermelho
            }
        }
        
        return classes_config.get(classe, classes_config["Mercenário"])
    
    @staticmethod
    def listar_classes():
        """Retorna lista de todas as classes disponíveis"""
        return ["Mercenário", "Clérigo", "Cavaleiro", "Assassino", "Feiticeiro", "Bárbaro"]
    
    @staticmethod
    def obter_cor_classe(classe):
        """Retorna a cor representativa da classe"""
        config = SistemaClasses.obter_atributos_classe(classe)
        return config.get("cor", (100, 100, 200))
