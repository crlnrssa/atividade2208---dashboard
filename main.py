from flask import render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, current_user, login_required
from config import app, db
from models import User, Event
from formulario import RegisterForm, LoginForm, EventForm
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    formulario = RegisterForm()
    if formulario.validate_on_submit():
        usu = formulario.username.data
        sen = formulario.password.data
        usu_ex = User.query.filter_by(username=usu).first()
        if usu_ex:
            flash('Usuário já existe!')
        else:
            novo_usuario = User(username=usu, password=generate_password_hash(sen))
            db.session.add(novo_usuario)
            db.session.commit()
            flash('Usuário criado com sucesso!')
            return redirect(url_for('login'))
    return render_template('register.html', form=formulario)

@app.route('/login', methods=['GET', 'POST'])
def login():
    formulario = LoginForm()
    if formulario.validate_on_submit():
        usu = formulario.username.data
        sen = formulario.password.data
        usuario = User.query.filter_by(username=usu).first()
        if usuario and check_password_hash(usuario.password, sen):
            login_user(usuario)
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha inválidos!')
    return render_template('login.html', form=formulario)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    filtro = request.args.get('filtro', 'meus')  # 'meus' ou 'todos'
    if filtro == 'todos':
        eventos = Event.query.all()
    else:
        eventos = Event.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', eventos=eventos, filtro=filtro, current_user=current_user)

@app.route('/create_event', methods=['GET', 'POST'])
@login_required
def create_event():
    form = EventForm()
    if form.validate_on_submit():
        evento = Event(
            event_name=form.event_name.data,
            event_date=form.event_date.data.strftime('%Y-%m-%d'),
            description=form.description.data,
            user_id=current_user.id
        )
        db.session.add(evento)
        db.session.commit()
        flash('Evento criado com sucesso!')
        return redirect(url_for('dashboard'))
    return render_template('create_event.html', form=form)

@app.route('/edit_event/<int:event_id>', methods=['GET', 'POST'])
@login_required
def edit_event(event_id):
    evento = Event.query.get_or_404(event_id)
    if evento.user_id != current_user.id:
        flash('Você não pode editar este evento.')
        return redirect(url_for('dashboard'))
    # Converte string para date para o WTForms
    if request.method == 'GET':
        try:
            evento.event_date = datetime.strptime(evento.event_date, '%Y-%m-%d').date()
        except Exception:
            evento.event_date = None
    form = EventForm(obj=evento)
    if form.validate_on_submit():
        evento.event_name = form.event_name.data
        if hasattr(form.event_date.data, 'strftime'):
            evento.event_date = form.event_date.data.strftime('%Y-%m-%d')
        else:
            evento.event_date = form.event_date.data
        evento.description = form.description.data
        db.session.commit()
        flash('Evento atualizado com sucesso!')
        return redirect(url_for('dashboard'))
    return render_template('edit_event.html', form=form)

@app.route('/delete_event/<int:event_id>', methods=['POST'])
@login_required
def delete_event(event_id):
    evento = Event.query.get_or_404(event_id)
    if evento.user_id != current_user.id:
        flash('Você não pode excluir este evento.')
        return redirect(url_for('dashboard'))
    db.session.delete(evento)
    db.session.commit()
    flash('Evento excluído!')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
