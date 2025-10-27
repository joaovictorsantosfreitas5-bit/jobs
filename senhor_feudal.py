
class SenhorFeudal:
    def __init__(self, nome="", inteligencia=5):
        self.nome = nome
        self.riqueza = 0
        self.inteligencia = inteligencia   # <-- atributo adicionado

    

    def receber_imposto(self, valor):
        self.riqueza += valor
        print(f"{self.nome} recebeu {valor} de imposto. Riqueza atual: {self.riqueza}")

    def comandar(self, feudo: Feudo):
        valor = feudo.coletar_impostos()
        print(f"{self.nome} comandou o feudo {feudo.nome} e recolheu {valor}.")
        if self.inteligencia > 5:
            # supondo que feudo tenha atributo de produção
            print(f"{self.nome} melhorou a produção de {feudo.nome}.")

