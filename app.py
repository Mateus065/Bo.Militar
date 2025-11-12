import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from models import Usuario, Ocorrencia, ArquivoOcorrencia, db
from database import init_db, login_manager
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
init_db(app)

# Configurações de upload
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Criar pasta de uploads se não existir
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')
        
        usuario = Usuario.query.filter_by(email=email).first()
        
        if usuario and usuario.verificar_senha(senha):
            login_user(usuario)
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Email ou senha inválidos.', 'danger')
    
    return render_template('login.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')
        tipo_conta = request.form.get('tipo_conta', 'cidadao')
        
        # Verificar se email já existe
        if Usuario.query.filter_by(email=email).first():
            flash('Email já cadastrado.', 'danger')
            return redirect(url_for('cadastro'))
        
        # Criar novo usuário
        novo_usuario = Usuario(email=email, tipo_conta=tipo_conta)
        novo_usuario.definir_senha(senha)
        
        db.session.add(novo_usuario)
        db.session.commit()
        
        flash('Cadastro realizado com sucesso! Faça login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('cadastro.html')

@app.route('/dashboard')
@login_required
def dashboard():
    # Buscar ocorrências do usuário
    if current_user.tipo_conta == 'atendente':
        ocorrencias = Ocorrencia.query.all()
    else:
        ocorrencias = Ocorrencia.query.filter_by(usuario_id=current_user.id).all()
    
    return render_template('dashboard.html', ocorrencias=ocorrencias, usuario=current_user)

@app.route('/nova-ocorrencia', methods=['GET', 'POST'])
@login_required
def nova_ocorrencia():
    if current_user.tipo_conta != 'cidadao':
        flash('Apenas cidadãos podem reportar ocorrências.', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        tipo_emergencia = request.form.get('tipo_emergencia')
        tipo_ocorrencia = request.form.get('tipo_ocorrencia')
        descricao = request.form.get('descricao')
        endereco = request.form.get('endereco')
        
        # Criar nova ocorrência
        ocorrencia = Ocorrencia(
            usuario_id=current_user.id,
            tipo_emergencia=tipo_emergencia,
            tipo_ocorrencia=tipo_ocorrencia,
            descricao=descricao,
            endereco=endereco,
            status='pendente'
        )
        
        db.session.add(ocorrencia)
        db.session.commit()
        
        # Processar arquivos
        if 'arquivos' in request.files:
            files = request.files.getlist('arquivos')
            for file in files:
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S_')
                    filename = timestamp + filename
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    
                    tipo_arquivo = 'imagem' if filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'} else 'video'
                    
                    arquivo = ArquivoOcorrencia(
                        ocorrencia_id=ocorrencia.id,
                        nome_arquivo=filename,
                        tipo_arquivo=tipo_arquivo
                    )
                    db.session.add(arquivo)
        
        db.session.commit()
        
        flash('Ocorrência reportada com sucesso!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('nova_ocorrencia.html')

@app.route('/ocorrencia/<int:id>')
@login_required
def ver_ocorrencia(id):
    ocorrencia = Ocorrencia.query.get_or_404(id)
    
    # Verificar permissões
    if current_user.tipo_conta == 'cidadao' and ocorrencia.usuario_id != current_user.id:
        flash('Você não tem permissão para ver esta ocorrência.', 'danger')
        return redirect(url_for('dashboard'))
    
    return render_template('ver_ocorrencia.html', ocorrencia=ocorrencia)

@app.route('/atualizar-status/<int:id>', methods=['POST'])
@login_required
def atualizar_status(id):
    # Apenas atendentes podem atualizar status
    if current_user.tipo_conta != 'atendente':
        return jsonify({'success': False, 'message': 'Sem permissão'}), 403
    
    ocorrencia = Ocorrencia.query.get_or_404(id)
    data = request.get_json()
    novo_status = data.get('status')
    
    if novo_status in ['pendente', 'em_atendimento', 'concluida']:
        ocorrencia.status = novo_status
        db.session.commit()
        return jsonify({'success': True})
    
    return jsonify({'success': False, 'message': 'Status inválido'}), 400

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='127.0.0.1', port=5000)