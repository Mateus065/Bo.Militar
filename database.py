"""
database.py - Configuração do banco de dados
Este arquivo NÃO deve importar de app.py para evitar importação circular
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from models import db, Usuario

# Inicializar login manager
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor, faça login para acessar esta página.'

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

def init_db(app):
    """Inicializa o banco de dados com a aplicação Flask"""
    
    # Configurações do banco de dados
    app.config['SECRET_KEY'] = 'sua-chave-secreta-aqui-mude-em-producao'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bomilitar.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Inicializar extensões com o app
    db.init_app(app)
    login_manager.init_app(app)