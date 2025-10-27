from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import IntegrityError

Base = declarative_base()

# =====================
# Modelo ORM - ESTRUTURA ANTIGA
# =====================
class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_usuario = Column(String, unique=True, nullable=False)
    senha = Column(String, nullable=False)  # COLUNA ORIGINAL


# =====================
# Classe Banco de Dados - VERSÃO SIMPLES
# =====================
class BancoDeDados:
    def __init__(self, nome_banco="jogo.db"):
        self.engine = create_engine(f"sqlite:///{nome_banco}", echo=False)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def criar_conta(self, nome, senha):
        """Cria conta sem hash (versão simples)"""
        usuario = Usuario(nome_usuario=nome, senha=senha)
        try:
            self.session.add(usuario)
            self.session.commit()
            return True, "✅ Conta criada com sucesso!"
        except IntegrityError:
            self.session.rollback()
            return False, "⚠️ Nome de usuário já existe!"
        except Exception as e:
            self.session.rollback()
            return False, f"❌ Erro: {str(e)}"

    def login(self, nome, senha):
        """Faz login verificando senha diretamente"""
        usuario = (
            self.session.query(Usuario)
            .filter_by(nome_usuario=nome, senha=senha)
            .first()
        )
        if usuario:
            return True, "🔓 Login bem-sucedido!"
        else:
            return False, "❌ Usuário ou senha incorretos!"

    def listar_usuarios(self):
        """Lista todos os usuários (para debug)"""
        usuarios = self.session.query(Usuario).all()
        return [(u.id, u.nome_usuario) for u in usuarios]


# =====================
# Exemplo de uso
# =====================
if __name__ == "__main__":
    banco = BancoDeDados()

    print("=== SISTEMA DE LOGIN SIMPLES ===")

    # Criar conta
    sucesso, mensagem = banco.criar_conta("Arthur", "1234")
    print(mensagem)

    # Tentar criar conta duplicada
    sucesso, mensagem = banco.criar_conta("Arthur", "outrasenha")
    print(mensagem)

    # Fazer login correto
    sucesso, mensagem = banco.login("Arthur", "1234")
    print(mensagem)

    # Fazer login errado
    sucesso, mensagem = banco.login("Arthur", "senhaerrada")
    print(mensagem)

    # Listar usuários
    print("\n📋 Usuários cadastrados:")
    usuarios = banco.listar_usuarios()
    for id, nome in usuarios:
        print(f"   ID: {id}, Nome: {nome}")
