"""
criar_banco.py - Cria o banco de dados sem iniciar o app completo
Execute: python criar_banco.py
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Criar uma aplicação Flask temporária apenas para criar o banco
print("🔄 Criando base de dados...")
print("-" * 60)

app = Flask(__name__)

# Configurar o banco de dados
app.config['SECRET_KEY'] = 'sua-chave-secreta'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ocorrencias.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar SQLAlchemy
db = SQLAlchemy(app)

# Agora importar os modelos
print("📦 Carregando modelos...")

from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

# Definir modelos aqui diretamente
class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(200), nullable=False)
    tipo_conta = db.Column(db.String(20), nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    ocorrencias = db.relationship('Ocorrencia', backref='usuario', lazy=True)
    
    def set_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)
    
    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

class Ocorrencia(db.Model):
    __tablename__ = 'ocorrencias'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    tipo_emergencia = db.Column(db.String(50), nullable=False)
    tipo_ocorrencia = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    endereco = db.Column(db.String(300))
    status = db.Column(db.String(20), default='pendente')
    prioridade = db.Column(db.String(20), default='Normal')
    nome_solicitante = db.Column(db.String(100))
    telefone = db.Column(db.String(20))
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    arquivos = db.relationship('ArquivoOcorrencia', backref='ocorrencia', lazy=True)

class ArquivoOcorrencia(db.Model):
    __tablename__ = 'arquivos_ocorrencia'
    
    id = db.Column(db.Integer, primary_key=True)
    ocorrencia_id = db.Column(db.Integer, db.ForeignKey('ocorrencias.id'), nullable=False)
    nome_arquivo = db.Column(db.String(200), nullable=False)
    caminho_arquivo = db.Column(db.String(300), nullable=False)
    tipo_arquivo = db.Column(db.String(20))
    data_upload = db.Column(db.DateTime, default=datetime.utcnow)

class Mensagem(db.Model):
    __tablename__ = 'mensagens'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    tipo = db.Column(db.String(20), default='usuario')
    lida = db.Column(db.Boolean, default=False)
    data_envio = db.Column(db.DateTime, default=datetime.utcnow)
    
    usuario = db.relationship('Usuario', backref='mensagens')

# Criar as tabelas
print("🔨 Criando tabelas...")

with app.app_context():
    try:
        db.create_all()
        
        print("\n✅ Base de dados criada com sucesso!")
        print("\n📊 Tabelas criadas:")
        print("  ✓ usuarios")
        print("  ✓ ocorrencias (com novos campos)")
        print("  ✓ arquivos_ocorrencia")
        print("  ✓ mensagens")
        
        print("\n📁 Arquivo criado:")
        print(f"  → ocorrencias.db")
        
        print("\n🆕 Novos campos em 'ocorrencias':")
        print("  • prioridade")
        print("  • nome_solicitante")
        print("  • telefone")
        print("  • observacoes")
        
        print("\n" + "=" * 60)
        print("✅ Pronto! Agora você pode executar seu app.py")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Erro ao criar banco de dados:")
        print(f"   {e}")
        import traceback
        traceback.print_exc()