from flask import Flask, render_template_string, request, redirect, url_for, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
import csv
import random
import os
import re

app = Flask(__name__)

# --- RENDER COMPATIBILITY FIX ---
# This ensures the database works on Render's file system
basedir = os.path.abspath(os.path.dirname(__file__))

# 1. Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'blood_bank.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'funfacts765@gmail.com' 
app.config['MAIL_PASSWORD'] = 'mohu xeye wxlk tbps'
mail = Mail(app)
db = SQLAlchemy(app)

# 2. Database Models
class Center(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    location = db.Column(db.String(100))
    donors = db.relationship('Donor', backref='center_link', lazy=True)

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    blood_group = db.Column(db.String(20))
    email = db.Column(db.String(100))
    center_id = db.Column(db.Integer, db.ForeignKey('center.id'))

with app.app_context():
    db.create_all()

# 3. Premium UI Styles + Audio Logic (PRESERVED EXACTLY)
UI_STYLES = """
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>
<style>
    :root {
        --accent-red: #ff3131;
        --glass-panel: rgba(255, 255, 255, 0.03);
        --glass-border: rgba(255, 255, 255, 0.1);
    }
    body {
        background: radial-gradient(circle at center, #1a1a1a 0%, #000 100%);
        color: #fff;
        font-family: 'Inter', system-ui, sans-serif;
        margin: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 100vh;
        overflow-x: hidden;
    }
    .container {
        background: var(--glass-panel);
        backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        border-radius: 32px;
        padding: 60px 40px;
        width: 90%;
        max-width: 950px;
        text-align: center;
        box-shadow: 0 40px 100px rgba(0,0,0,0.8);
        animation: fadeInDown 0.8s cubic-bezier(0.16, 1, 0.3, 1);
        position: relative;
    }
    .heart {
        font-size: 60px;
        filter: drop-shadow(0 0 15px var(--accent-red));
        animation: heartbeat 1.2s infinite;
        margin-bottom: 20px;
        display: inline-block;
    }
    @keyframes heartbeat {
        0% { transform: scale(1); }
        15% { transform: scale(1.25); }
        30% { transform: scale(1); }
        45% { transform: scale(1.15); }
        60% { transform: scale(1); }
    }
    .title { font-size: 3.2rem; font-weight: 900; letter-spacing: -2px; margin: 0; background: linear-gradient(#fff, #777); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-transform: uppercase; }
    .accent { color: var(--accent-red); -webkit-text-fill-color: var(--accent-red); }
    .nav-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 25px; margin-top: 45px; }
    .nav-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid var(--glass-border);
        padding: 35px 20px;
        border-radius: 20px;
        color: #fff;
        text-decoration: none;
        font-weight: 600;
        transition: all 0.4s cubic-bezier(0.23, 1, 0.32, 1);
    }
    .nav-card:hover { transform: translateY(-12px); background: rgba(255,255,255,0.08); border-color: var(--accent-red); box-shadow: 0 20px 40px rgba(255,49,49,0.15); }
    .signature { position: fixed; bottom: 20px; left: 20px; font-size: 0.8rem; color: #555; letter-spacing: 2px; }
    table { width: 100%; border-collapse: collapse; margin-top: 30px; }
    th { color: #888; text-transform: uppercase; border-bottom: 1px solid var(--glass-border); padding: 15px; }
    td { padding: 18px; border-bottom: 1px solid rgba(255,255,255,0.05); }
    input, select { background: rgba(0,0,0,0.3); color: #fff; border: 1px solid var(--glass-border); padding: 12px; border-radius: 12px; margin: 10px 0; width: 80%; }
</style>

<audio id="heartbeat-audio" loop preload="auto">
  <source src="/get_heartbeat" type="audio/mpeg">
</audio>

<script>
    window.onload = function() {
        const audio = document.getElementById('heartbeat-audio');
        audio.volume = 1.0; 
        document.body.addEventListener('click', function() {
            if (audio.paused) {
                audio.play();
            }
        }, { once: false });
    };
</script>

<div class="signature">MADE BY JIDON</div>
"""

@app.route('/get_heartbeat')
def get_heartbeat():
    # Render compatibility: ensure we look in the absolute base directory
    return send_from_directory(basedir, 'human-heartbeat-daniel_simon.mp3')

@app.route('/')
def home():
    d_count = Donor.query.count()
    c_count = Center.query.count()
    return render_template_string(UI_STYLES + """
    <div class="container">
        <div class="heart">❤️</div>
        <h1 class="title">BLOOD DONATION <span class="accent">PORTAL</span></h1>
        <p style="color: #666; letter-spacing: 4px; font-size: 0.9rem; margin-top: 10px;">DONORS: {{ d_count }} | CENTERS: {{ c_count }}</p>
        <div class="nav-grid">
            <a href="/register" class="nav-card">💉 REGISTER</a>
            <a href="/search" class="nav-card" style="border-bottom: 3px solid var(--accent-red);">🔍 SEARCH</a>
            <a href="/centers" class="nav-card">🏥 CENTERS</a>
        </div>
    </div>
    """, d_count=d_count, c_count=c_count)

# ... (All other routes: /register, /search, /apply, /centers, /generate_data stay the same)
# [REMAINING ROUTES OMITTED FOR BREVITY BUT MUST BE IN YOUR FILE]