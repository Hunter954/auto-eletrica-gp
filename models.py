from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class BusinessInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(160), default='Auto Elétrica GP')
    slogan = db.Column(db.String(220), default='Especialistas em elétrica automotiva e ar-condicionado')
    description = db.Column(db.Text, default='Há mais de 13 anos na Tri-fronteira, fazemos diagnóstico na hora, usamos peças de qualidade e entregamos garantia em cada serviço.')
    phone = db.Column(db.String(60), default='(49) 99978-2114')
    whatsapp = db.Column(db.String(30), default='5549999782114')
    address = db.Column(db.String(255), default='Av. Brasília, 110 - Centro, Barracão - PR, 85700-000')
    opening_hours = db.Column(db.Text, default='Segunda a sexta: 08:00–11:30, 13:00–18:00. Sábado e domingo: fechado.')
    google_maps_embed = db.Column(db.Text, default='')
    google_maps_link = db.Column(db.Text, default='https://www.google.com/maps/search/?api=1&query=Auto+El%C3%A9trica+GP+Av.+Bras%C3%ADlia+110+Barrac%C3%A3o+PR')
    instagram = db.Column(db.String(160), default='')
    rating = db.Column(db.String(20), default='4,9')
    reviews_count = db.Column(db.String(40), default='33 avaliações no Google')
    hero_video_url = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Lead(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(60), nullable=False)
    car_model = db.Column(db.String(120), nullable=False)
    car_year = db.Column(db.String(20), nullable=False)
    problem = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class GalleryImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    rating = db.Column(db.Integer, default=5)
    comment = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(80), default='Google')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
