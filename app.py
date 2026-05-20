import os
import uuid
from urllib.parse import quote
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, abort
from werkzeug.security import check_password_hash, generate_password_hash
from config import Config
from models import db, BusinessInfo, Lead, GalleryImage, Review
from forms import allowed_file, safe_filename, required_fields

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

SERVICES = [
    ('fa-car-battery', 'Diagnóstico elétrico automotivo', 'Identificação precisa de falhas elétricas com análise técnica.'),
    ('fa-battery-full', 'Troca e teste de bateria', 'Teste de carga, substituição e orientação para evitar pane.'),
    ('fa-bolt', 'Alternador', 'Diagnóstico e manutenção do sistema de carga do veículo.'),
    ('fa-gears', 'Motor de partida', 'Correção de falhas na partida com solução segura.'),
    ('fa-microchip', 'Injeção eletrônica', 'Avaliação de sensores, módulos e falhas no painel.'),
    ('fa-lightbulb', 'Iluminação automotiva', 'Faróis, lanternas, lâmpadas e correção de mau contato.'),
    ('fa-network-wired', 'Chicote elétrico', 'Revisão de cabos, conectores, aterramento e isolamentos.'),
    ('fa-plug', 'Fusíveis e relés', 'Diagnóstico de curtos, fusíveis queimando e relés defeituosos.'),
    ('fa-lock', 'Alarmes, travas e vidros elétricos', 'Reparo e instalação de sistemas de conforto e segurança.'),
    ('fa-tablet-screen-button', 'Scanner automotivo', 'Leitura de códigos e análise eletrônica para diagnóstico rápido.'),
    ('fa-screwdriver-wrench', 'Instalação de acessórios', 'Instalações feitas com cuidado para preservar o sistema elétrico.'),
    ('fa-shield-halved', 'Manutenção preventiva', 'Prevenção de falhas que podem deixar você na mão.'),
]

PROBLEMS = [
    ('fa-power-off', 'Carro não liga'), ('fa-car-battery', 'Luz da bateria acesa'),
    ('fa-lightbulb', 'Faróis fracos ou piscando'), ('fa-bolt', 'Problemas no alternador'),
    ('fa-gears', 'Motor de partida falhando'), ('fa-triangle-exclamation', 'Pane elétrica'),
    ('fa-plug-circle-bolt', 'Fusíveis queimando'), ('fa-microchip', 'Problemas na injeção eletrônica'),
    ('fa-car-side', 'Vidro elétrico, trava ou alarme com defeito'), ('fa-volume-high', 'Som automotivo ou acessórios sem funcionar'),
]

DIFFERENTIALS = [
    'Diagnóstico rápido e preciso', 'Atendimento transparente', 'Equipe especializada', 'Equipamentos modernos',
    'Peças e soluções confiáveis', 'Foco em resolver o problema de verdade', 'Atendimento humanizado', 'Orçamento claro antes do serviço'
]

DEFAULT_REVIEWS = [
    ('Kelly Comunicações', 5, 'Sem palavras, são profissionais atenciosos, super recomendo.'),
    ('Rei das Chaves', 5, 'Excelente serviço, padrão concessionária.'),
    ('Tatico Rigon', 5, 'Muito bem atendido, gerente cordial e disposto.'),
]

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get('admin_logged'):
            return redirect(url_for('admin_login'))
        return view(*args, **kwargs)
    return wrapped

def get_business():
    business = BusinessInfo.query.first()
    if not business:
        business = BusinessInfo()
        db.session.add(business)
        db.session.commit()
    return business

def wa_link(text='Olá, vim pelo site da Auto Elétrica GP e gostaria de um orçamento.'):
    business = BusinessInfo.query.first()
    number = (business.whatsapp if business and business.whatsapp else app.config['WHATSAPP_NUMBER']).replace('+', '').replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
    return f'https://wa.me/{number}?text={quote(text)}'

@app.context_processor
def inject_globals():
    return {'wa_link': wa_link}

@app.before_request
def setup_database():
    if not getattr(app, '_db_ready', False):
        db.create_all()
        business = get_business()
        if Review.query.count() == 0:
            for name, rating, comment in DEFAULT_REVIEWS:
                db.session.add(Review(customer_name=name, rating=rating, comment=comment, source='Google'))
            db.session.commit()
        app._db_ready = True

@app.route('/')
def index():
    business = get_business()
    gallery = GalleryImage.query.order_by(GalleryImage.created_at.desc()).limit(12).all()
    reviews = Review.query.order_by(Review.created_at.desc()).limit(6).all()
    return render_template('index.html', business=business, gallery=gallery, reviews=reviews, services=SERVICES, problems=PROBLEMS, differentials=DIFFERENTIALS)

@app.route('/lead', methods=['POST'])
def create_lead():
    missing = required_fields(request.form, {'name': 'Nome', 'phone': 'Telefone', 'car_model': 'Modelo do carro', 'car_year': 'Ano', 'problem': 'Problema'})
    if missing:
        flash('Preencha: ' + ', '.join(missing), 'danger')
        return redirect(url_for('index') + '#orcamento')
    lead = Lead(
        name=request.form['name'].strip(), phone=request.form['phone'].strip(), car_model=request.form['car_model'].strip(),
        car_year=request.form['car_year'].strip(), problem=request.form['problem'].strip()
    )
    db.session.add(lead)
    db.session.commit()
    msg = f"Olá, vim pelo site da Auto Elétrica Soluções Automotivas. Meu nome é {lead.name}, tenho um {lead.car_model}/{lead.car_year} e estou com o seguinte problema: {lead.problem}. Gostaria de um orçamento."
    return redirect(wa_link(msg))

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form.get('password', '')
        configured = app.config['ADMIN_PASSWORD']
        valid = False
        if configured.startswith('pbkdf2:') or configured.startswith('scrypt:'):
            valid = check_password_hash(configured, password)
        else:
            valid = bool(configured) and password == configured
        if request.form.get('username') == app.config['ADMIN_USERNAME'] and valid:
            session['admin_logged'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Usuário ou senha inválidos. Defina ADMIN_PASSWORD no ambiente.', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    business = get_business()
    if request.method == 'POST':
        for field in ['company_name','slogan','description','phone','whatsapp','address','opening_hours','google_maps_embed','google_maps_link','instagram','rating','reviews_count']:
            setattr(business, field, request.form.get(field, '').strip())
        video = request.files.get('hero_video')
        if video and video.filename:
            if not allowed_file(video.filename, app.config['ALLOWED_VIDEO_EXTENSIONS']):
                flash('Formato de vídeo inválido. Use mp4, webm ou mov.', 'danger')
                return redirect(url_for('admin_dashboard'))
            ext = safe_filename(video.filename).rsplit('.', 1)[1].lower()
            filename = f"hero-{uuid.uuid4().hex}.{ext}"
            video.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            business.hero_video_url = url_for('uploaded_file', filename=filename)
        db.session.commit()
        flash('Informações atualizadas com sucesso.', 'success')
        return redirect(url_for('admin_dashboard'))
    leads_count = Lead.query.count()
    gallery_count = GalleryImage.query.count()
    return render_template('admin_dashboard.html', business=business, leads_count=leads_count, gallery_count=gallery_count)

@app.route('/admin/gallery', methods=['GET', 'POST'])
@login_required
def admin_gallery():
    if request.method == 'POST':
        image = request.files.get('image')
        if not image or not image.filename:
            flash('Selecione uma imagem.', 'danger')
            return redirect(url_for('admin_gallery'))
        if not allowed_file(image.filename, app.config['ALLOWED_IMAGE_EXTENSIONS']):
            flash('Formato inválido. Use jpg, jpeg, png ou webp.', 'danger')
            return redirect(url_for('admin_gallery'))
        original = safe_filename(image.filename)
        ext = original.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        db.session.add(GalleryImage(filename=filename, original_name=original, image_url=url_for('uploaded_file', filename=filename)))
        db.session.commit()
        flash('Imagem enviada.', 'success')
        return redirect(url_for('admin_gallery'))
    images = GalleryImage.query.order_by(GalleryImage.created_at.desc()).all()
    return render_template('admin_gallery.html', images=images)

@app.route('/admin/gallery/delete/<int:image_id>', methods=['POST'])
@login_required
def delete_gallery(image_id):
    image = GalleryImage.query.get_or_404(image_id)
    try:
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], image.filename))
    except FileNotFoundError:
        pass
    db.session.delete(image)
    db.session.commit()
    flash('Imagem excluída.', 'success')
    return redirect(url_for('admin_gallery'))

@app.route('/admin/leads')
@login_required
def admin_leads():
    leads = Lead.query.order_by(Lead.created_at.desc()).all()
    return render_template('admin_leads.html', leads=leads)

@app.route('/admin/leads/delete/<int:lead_id>', methods=['POST'])
@login_required
def delete_lead(lead_id):
    lead = Lead.query.get_or_404(lead_id)
    db.session.delete(lead)
    db.session.commit()
    flash('Lead excluído.', 'success')
    return redirect(url_for('admin_leads'))

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_ENV') != 'production')
