from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    tipo_conta = db.Column(db.String(20), nullable=False, default='cidadao')
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    ocorrencias = db.relationship('Ocorrencia', backref='usuario', lazy=True, cascade='all, delete-orphan')
    
    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)
    
    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

class Ocorrencia(db.Model):
    __tablename__ = 'ocorrencias'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    tipo_emergencia = db.Column(db.String(100), nullable=False)
    tipo_ocorrencia = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    endereco = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='pendente')
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    arquivos = db.relationship('ArquivoOcorrencia', backref='ocorrencia', lazy=True, cascade='all, delete-orphan')

class ArquivoOcorrencia(db.Model):
    __tablename__ = 'arquivos_ocorrencias'
    
    id = db.Column(db.Integer, primary_key=True)
    ocorrencia_id = db.Column(db.Integer, db.ForeignKey('ocorrencias.id'), nullable=False)
    nome_arquivo = db.Column(db.String(255), nullable=False)
    tipo_arquivo = db.Column(db.String(20), nullable=False)
    data_upload = db.Column(db.DateTime, default=datetime.utcnow)