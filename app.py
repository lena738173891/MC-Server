import os
from flask import Flask, render_template_string, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "eversmp_black_white_2026"

ADMIN_PASSWORD = "1234"

# Zentraler Daten-State (Live via /admin veränderbar)
site_data = {
    "name": "4ever SMP",
    "version": "1.21.4+",
    "ip": "4everSMP.emerald-mc.de",
    "discord": "https://discord.com/invite/mwyqSr3v5Q",
    "maintenance": False,
    "announcement": "🔥 Season Start ist live! Tritt jetzt dem Discord bei und sichere dir deinen Claim.",
    "subtitle": "Erlebe butterweiche 20 TPS, eine aktive Community, spannende Events und echten Pay-to-Win-Schutz.",
    "team": [
        {"name": "JojooGHG", "role": "OWNER", "class": "rank-owner"},
        {"name": "scoumdaniel", "role": "ADMIN", "class": "rank-admin"}
    ],
    "shop": [
        {
            "id": 1,
            "name": "VIP Rang",
            "price": "4,99 €",
            "badge": "BELIEBT",
            "perks": "Farbiger Chat, /hat Befehl, 3 Home-Punkte, VIP-Prefix in Tablist"
        },
        {
            "id": 2,
            "name": "MVP+ Rang",
            "price": "9,99 €",
            "badge": "BESTSELLER",
            "perks": "Alle VIP-Rechte, /fly in der Lobby, 6 Home-Punkte, exklusive Partikel"
        },
        {
            "id": 3,
            "name": "3x Mystery Crate Key",
            "price": "2,49 €",
            "badge": "ITEM",
            "perks": "Öffne 3 seltene Kisten am Spawn für einzigartige Tools & Custom Items"
        }
    ],
    "mods": [
        {"name": "Sodium & Iris", "desc": "Sorgt für maximale FPS und volle Shader-Unterstützung."},
        {"name": "AppleSkin", "desc": "Zeigt dir Hunger- und Sättigungswerte direkt im HUD an."},
        {"name": "3D Skin Layers", "desc": "Stellt zweite Skin-Ebenen plastisch und detailreich dar."},
        {"name": "Better Ping Display", "desc": "Zeigt den exakten Ping in Millisekunden in der Tablist."},
        {"name": "Bobby", "desc": "Erlaubt höhere Sichtweiten lokal über das Server-Limit hinaus."},
        {"name": "Full Bright", "desc": "Hellt dunkle Höhlen ohne illegale Cheats übersichtlich auf."},
        {"name": "Replay Mod", "desc": "Nimm kinoreife Cinematic-Videos deiner Bauwerke auf."},
        {"name": "Simple Voice Chat", "desc": "Räumliches Sprach-Audio direkt mit Spielern in deiner Nähe."}
    ]
}

MASTER_CSS = """
    @import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@600;700&display=swap');

    * { margin: 0; padding: 0; box-sizing: border-box; }
    html { scroll-behavior: smooth; }

    body {
        background: #000000;
        color: #ffffff;
        font-family: 'Inter', sans-serif;
        overflow-x: hidden;
    }

    .background {
        position: fixed; inset: 0; z-index: -2;
        background:
            radial-gradient(circle at 20% 20%, rgba(255,255,255,.07), transparent 35%),
            radial-gradient(circle at 80% 70%, rgba(255,255,255,.04), transparent 35%),
            #000000;
    }

    .particles { position: fixed; inset: 0; pointer-events: none; z-index: -1; }
    .particle {
        position: absolute; width: 3px; height: 3px;
        background: #ffffff; box-shadow: 0 0 10px #ffffff;
        border-radius: 50%; animation: float linear infinite;
    }
    @keyframes float {
        from { transform: translateY(110vh); opacity: 0; }
        20%, 80% { opacity: 0.7; }
        to { transform: translateY(-10vh); opacity: 0; }
    }

    /* Navbar */
    nav {
        position: fixed; top: 0; width: 100%; z-index: 100;
        padding: 20px 7%; display: flex; align-items: center; justify-content: space-between;
        background: rgba(0, 0, 0, 0.85); backdrop-filter: blur(15px);
        border-bottom: 1px solid rgba(255,255,255,0.1);
    }
    .logo {
        font-family: "Press Start 2P", cursive; color: #ffffff; font-size: 15px;
        text-shadow: 0 0 15px rgba(255,255,255,0.4); text-decoration: none;
    }
    nav ul { display: flex; list-style: none; gap: 24px; align-items: center; }
    nav a { color: #888888; text-decoration: none; font-weight: 700; transition: .3s; font-size: 14px; }
    nav a:hover { color: #ffffff; text-shadow: 0 0 10px #ffffff; }

    .nav-btn-store {
        padding: 8px 16px; background: #ffffff; color: #000000; border-radius: 8px; font-weight: 800; font-size: 13px;
        box-shadow: 0 0 20px rgba(255,255,255,0.2); transition: 0.3s;
    }
    .nav-btn-store:hover { background: #e5e5e5; transform: translateY(-2px); color: #000000 !important; }

    .nav-btn-admin {
        padding: 8px 14px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.15);
        color: #888888; border-radius: 8px; font-weight: 700; font-size: 13px; transition: 0.3s;
    }
    .nav-btn-admin:hover { border-color: #ffffff; color: #ffffff; }

    /* Hero */
    .hero {
        min-height: 100vh; display: flex; align-items: center; justify-content: center;
        text-align: center; padding: 120px 20px 80px;
    }
    .hero-content { max-width: 900px; }
    .badge {
        display: inline-block; padding: 10px 18px; border: 1px solid rgba(255,255,255,0.3); color: #ffffff;
        border-radius: 30px; margin-bottom: 25px; background: rgba(255,255,255,0.05);
        box-shadow: 0 0 25px rgba(255,255,255,0.1); font-weight: 700; font-size: 13px;
    }
    h1 {
        font-family: "Press Start 2P", cursive; font-size: clamp(32px, 6vw, 72px);
        line-height: 1.25; margin-bottom: 25px; color: white;
        text-shadow: 5px 5px 0 #222222, 0 0 35px rgba(255,255,255,0.3);
    }
    h1 span { color: #ffffff; border-bottom: 3px solid #ffffff; padding-bottom: 4px; }
    .hero p { color: #888888; font-size: 18px; max-width: 650px; margin: auto; line-height: 1.7; }

    .buttons { margin-top: 35px; display: flex; justify-content: center; gap: 15px; flex-wrap: wrap; }
    .btn {
        padding: 16px 28px; border-radius: 10px; text-decoration: none; font-weight: 800;
        transition: .3s; cursor: pointer; border: none; font-size: 15px; display: inline-flex; align-items: center; gap: 8px;
    }
    .btn-green { background: #ffffff; color: #000000; box-shadow: 0 0 30px rgba(255,255,255,0.2); }
    .btn-green:hover { transform: translateY(-4px) scale(1.03); box-shadow: 0 0 45px rgba(255,255,255,0.4); background: #e5e5e5; }
    .btn-dark { background: #0a0a0a; color: #ffffff; border: 1px solid #333333; }
    .btn-dark:hover { border-color: #ffffff; transform: translateY(-4px); }

    section { padding: 100px 7%; }
    .section-title { text-align: center; margin-bottom: 55px; }
    .section-title h2 { font-family: "Press Start 2P", cursive; font-size: 26px; margin-bottom: 15px; }
    .section-title h2 span { color: #ffffff; }
    .section-title p { color: #777777; }

    /* Server Card */
    .server-card {
        max-width: 800px; margin: auto; padding: 45px;
        background: #080808;
        border: 1px solid #222222; border-radius: 18px; text-align: center;
        box-shadow: 0 20px 70px rgba(0,0,0,.8); transition: .4s;
    }
    .server-card:hover { transform: translateY(-8px); border-color: #666666; box-shadow: 0 20px 70px rgba(255,255,255,.05); }

    .status { display: inline-flex; align-items: center; gap: 8px; color: #ffffff; margin-bottom: 25px; font-weight: 700; }
    .status-dot {
        width: 10px; height: 10px; border-radius: 50%; background: #ffffff;
        box-shadow: 0 0 15px #ffffff; animation: pulse 1.5s infinite;
    }
    @keyframes pulse { 50% { transform: scale(1.4); opacity: .4; } }

    .ip-box {
        display: flex; max-width: 600px; margin: 25px auto;
        background: #000000; border: 1px solid #333333; border-radius: 10px; overflow: hidden;
    }
    .ip { flex: 1; padding: 18px; font-family: 'JetBrains Mono', monospace; font-size: 17px; color: #ffffff; }
    .copy { padding: 0 25px; border: none; background: #ffffff; color: #000000; font-weight: 800; cursor: pointer; transition: 0.2s; }
    .copy:hover { background: #cccccc; }

    /* Features */
    .features { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; max-width: 1100px; margin: auto; }
    .feature { background: #080808; border: 1px solid #222222; padding: 30px; border-radius: 15px; transition: .3s; }
    .feature:hover { transform: translateY(-8px); border-color: #ffffff; }
    .feature-icon { font-size: 35px; margin-bottom: 20px; filter: grayscale(100%); }
    .feature h3 { margin-bottom: 10px; font-size: 18px; }
    .feature p { color: #888888; line-height: 1.6; font-size: 14px; }

    /* Team */
    .team { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 25px; max-width: 800px; margin: auto; }
    .member { text-align: center; padding: 30px 20px; background: #080808; border: 1px solid #222222; border-radius: 16px; transition: .3s; }
    .member:hover { transform: translateY(-10px); border-color: #ffffff; }
    .avatar {
        width: 80px; height: 80px; margin: 0 auto 20px; border-radius: 12px;
        background: #151515; border: 2px solid #ffffff; display: flex; align-items: center;
        justify-content: center; box-shadow: 0 0 25px rgba(255,255,255,.15); overflow: hidden;
    }
    .avatar img { width: 100%; height: 100%; image-rendering: pixelated; filter: grayscale(20%); }
    .rank { display: inline-block; margin-top: 10px; font-size: 12px; font-weight: 800; }
    .rank-owner { color: #ffffff; text-shadow: 0 0 10px rgba(255, 255, 255, 0.8); }
    .rank-admin { color: #aaaaaa; text-shadow: 0 0 10px rgba(170, 170, 170, 0.6); }

    /* Discord */
    .discord {
        max-width: 900px; margin: auto; padding: 60px 30px; text-align: center;
        background: #080808;
        border: 1px solid #333333; border-radius: 20px;
    }
    .discord h2 { font-family: "Press Start 2P", cursive; font-size: 23px; margin-bottom: 20px; }
    .discord p { color: #888888; margin-bottom: 30px; font-size: 15px; }

    footer { padding: 40px 7%; text-align: center; border-top: 1px solid #1a1a1a; color: #555555; font-size: 14px; }
    footer span { color: #ffffff; }

    .reveal { opacity: 0; transform: translateY(40px); transition: 0.8s ease; }
    .reveal.active { opacity: 1; transform: translateY(0); }

    @media (max-width: 700px) {
        nav ul { display: none; }
        nav { justify-content: center; }
        section { padding: 75px 5%; }
        .server-card { padding: 30px 18px; }
        .ip-box { flex-direction: column; }
        .copy { padding: 15px; }
    }
"""

HTML_MAIN = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ data.name }} — Official Minecraft Server</title>
    <style>""" + MASTER_CSS + """</style>
</head>
<body>
<div class="background"></div>
<div class="particles" id="particles"></div>

<nav>
    <a href="/" class="logo">{{ data.name }}</a>
    <ul>
        <li><a href="#home">Home</a></li>
        <li><a href="#server">Server</a></li>
        <li><a href="#team">Team</a></li>
        <li><a href="#discord">Discord</a></li>
        <li><a href="/mods">Allowed Mods</a></li>
        <li><a href="/shop" class="nav-btn-store">🛒 Store</a></li>
        <li><a href="/admin" class="nav-btn-admin">⚙️ Admin</a></li>
    </ul>
</nav>

<section class="hero" id="home">
    <div class="hero-content reveal">
        <div class="badge" id="heroBadge">● SERVER ONLINE</div>
        <h1>DEIN<br><span>MINECRAFT</span><br>SERVER</h1>
        <p>{{ data.subtitle }}</p>
        <div class="buttons">
            <a href="#server" class="btn btn-green">Server beitreten</a>
            <a href="{{ data.discord }}" target="_blank" class="btn btn-dark">💬 Discord beitreten</a>
        </div>
    </div>
</section>

<section id="server">
    <div class="section-title reveal">
        <h2>SERVER <span>INFO</span></h2>
        <p>Verbinde dich jetzt mit unserer Welt.</p>
    </div>
    <div class="server-card reveal">
        <div class="status">
            <div class="status-dot" id="statusDot"></div>
            <span id="statusText">Server Online</span>
        </div>
        <h2>{{ data.name }}</h2>
        <p style="color:#888; margin-top:12px;">Java Edition • Version {{ data.version }} • Survival</p>
        <div class="ip-box">
            <div class="ip" id="serverIP">{{ data.ip }}</div>
            <button class="copy" onclick="copyIP()">KOPIEREN</button>
        </div>
        <p id="copyMessage" style="color:#ffffff; height:20px; font-weight:700;"></p>
    </div>
</section>

<section>
    <div class="section-title reveal">
        <h2>WARUM <span>{{ data.name }}?</span></h2>
        <p>Das erwartet dich auf unserem Netzwerk.</p>
    </div>
    <div class="features">
        <div class="feature reveal">
            <div class="feature-icon">🌎</div>
            <h3>Große Welt</h3>
            <p>Erkunde eine atemberaubende Minecraft-Welt und errichte deine eigene Base.</p>
        </div>
        <div class="feature reveal">
            <div class="feature-icon">⚡</div>
            <h3>Lagfreie 20 TPS</h3>
            <p>High-End Root-Hardware garantiert dir permanent butterweiches Gameplay.</p>
        </div>
        <div class="feature reveal">
            <div class="feature-icon">👥</div>
            <h3>Aktive Community</h3>
            <p>Finde neue Mitspieler, gründe Clans und spiele gemeinsam.</p>
        </div>
        <div class="feature reveal">
            <div class="feature-icon">🛡️</div>
            <h3>Faires Team</h3>
            <p>Kompetenter Support und konstanter Schutz vor Griefing rund um die Uhr.</p>
        </div>
    </div>
</section>

<section id="team">
    <div class="section-title reveal">
        <h2>UNSER <span>TEAM</span></h2>
        <p>Die Köpfe hinter dem Projekt.</p>
    </div>
    <div class="team">
        {% for member in data.team %}
        <div class="member reveal">
            <div class="avatar">
                <img src="https://mc-heads.net/avatar/{{ member.name }}/80" alt="{{ member.name }}">
            </div>
            <h3>{{ member.name }}</h3>
            <span class="rank {{ member.class }}">{{ member.role }}</span>
        </div>
        {% endfor %}
    </div>
</section>

<section id="discord">
    <div class="discord reveal">
        <h2>DISCORD COMMUNITY</h2>
        <p>Komm auf unseren Discord-Server, um keine Events, Giveaways oder Updates zu verpassen.</p>
        <a href="{{ data.discord }}" target="_blank" class="btn btn-green">💬 Discord beitreten</a>
    </div>
</section>

<footer>© 2026 <span>{{ data.name }}</span> — Alle Rechte vorbehalten.</footer>

<script>
    const particleContainer = document.getElementById("particles");
    for (let i = 0; i < 45; i++) {
        const p = document.createElement("div");
        p.classList.add("particle");
        p.style.left = Math.random() * 100 + "%";
        p.style.animationDuration = (5 + Math.random() * 10) + "s";
        p.style.animationDelay = Math.random() * 10 + "s";
        p.style.opacity = Math.random();
        particleContainer.appendChild(p);
    }

    function copyIP() {
        const ip = document.getElementById("serverIP").innerText;
        const msg = document.getElementById("copyMessage");
        navigator.clipboard.writeText(ip);
        msg.innerText = "✓ IP wurde erfolgreich kopiert!";
        setTimeout(() => { msg.innerText = ""; }, 2500);
    }

    const reveals = document.querySelectorAll(".reveal");
    function revealOnScroll() {
        reveals.forEach(el => {
            if (el.getBoundingClientRect().top < window.innerHeight - 100) {
                el.classList.add("active");
            }
        });
    }
    window.addEventListener("scroll", revealOnScroll);
    revealOnScroll();

    document.addEventListener("mousemove", e => {
        document.body.style.background = `radial-gradient(500px circle at ${e.clientX}px ${e.clientY}px, rgba(255,255,255,.05), #000000 70%)`;
    });

    fetch('https://api.mcsrvstat.us/3/{{ data.ip }}')
        .then(res => res.json())
        .then(info => {
            const txt = document.getElementById('statusText');
            const dot = document.getElementById('statusDot');
            const badge = document.getElementById('heroBadge');
            if (info.online) {
                txt.innerText = info.players.online + ' / ' + info.players.max + ' Spieler online';
                badge.innerText = '● ' + info.players.online + ' SPIELER ONLINE';
            } else {
                txt.innerText = 'Server Offline';
                dot.style.background = '#666666';
                dot.style.boxShadow = 'none';
                badge.innerText = '○ SERVER OFFLINE';
            }
        }).catch(() => {});
</script>
</body>
</html>
"""

HTML_MODS = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Allowed Mods — {{ data.name }}</title>
    <style>
        """ + MASTER_CSS + """
        .page-header { padding: 120px 0 40px; text-align: center; }
        .page-header h1 { font-size: 36px; }
        .mods-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; max-width: 1100px; margin: 0 auto 80px; padding: 0 20px; }
        .mod-card { background: #080808; border: 1px solid #222222; padding: 26px; border-radius: 16px; transition: 0.3s; }
        .mod-card:hover { border-color: #ffffff; transform: translateY(-4px); }
        .mod-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
        .mod-tag { font-size: 10px; font-weight: 800; padding: 4px 10px; border-radius: 6px; background: rgba(255,255,255,0.1); color: #ffffff; border: 1px solid rgba(255,255,255,0.3); }
        .mod-card p { color: #888888; font-size: 14px; line-height: 1.6; }
    </style>
</head>
<body>
<div class="background"></div>
<nav>
    <a href="/" class="logo">{{ data.name }}</a>
    <ul>
        <li><a href="/">Home</a></li>
        <li><a href="/mods" style="color:#ffffff;">Allowed Mods</a></li>
        <li><a href="/shop" class="nav-btn-store">🛒 Store</a></li>
        <li><a href="/admin" class="nav-btn-admin">⚙️ Admin</a></li>
    </ul>
</nav>

<div class="page-header">
    <h1>Erlaubte <span>Client-Mods</span></h1>
    <p style="color:#888888; margin-top:10px;">Diese Mods sind auf {{ data.name }} offiziell gestattet.</p>
</div>

<div class="mods-grid">
    {% for mod in data.mods %}
    <div class="mod-card">
        <div class="mod-top">
            <h3>{{ mod.name }}</h3>
            <span class="mod-tag">ERLAUBT</span>
        </div>
        <p>{{ mod.desc }}</p>
    </div>
    {% endfor %}
</div>

<footer>© 2026 <span>{{ data.name }}</span> — Alle Rechte vorbehalten.</footer>
</body>
</html>
"""

HTML_SHOP = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Store — {{ data.name }}</title>
    <style>
        """ + MASTER_CSS + """
        .page-header { padding: 120px 0 40px; text-align: center; }
        .shop-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 24px; max-width: 1100px; margin: 0 auto 80px; padding: 0 20px; }
        .shop-card {
            background: #080808; border: 1px solid #222222; border-radius: 20px; padding: 32px;
            display: flex; flex-direction: column; justify-content: space-between; transition: 0.3s;
        }
        .shop-card:hover { border-color: #ffffff; transform: translateY(-5px); box-shadow: 0 20px 40px rgba(0,0,0,0.8); }
        .s-badge { display: inline-block; padding: 5px 12px; border-radius: 99px; font-size: 11px; font-weight: 800; color: #000000; background: #ffffff; margin-bottom: 16px; width: fit-content; }
        .s-name { font-size: 24px; font-weight: 800; margin-bottom: 6px; }
        .s-price { font-size: 28px; font-weight: 800; font-family: 'JetBrains Mono', monospace; color: #ffffff; margin-bottom: 16px; }
        .s-perks { color: #888888; font-size: 14px; line-height: 1.6; background: rgba(255,255,255,0.02); padding: 16px; border-radius: 12px; border: 1px solid #222222; margin-bottom: 24px; }
        .buy-btn { width: 100%; padding: 14px; background: #ffffff; color: #000000; border-radius: 10px; font-weight: 800; border: none; cursor: pointer; transition: 0.2s; }
        .buy-btn:hover { background: #cccccc; transform: scale(1.02); }

        .modal { position: fixed; inset: 0; background: rgba(0, 0, 0, 0.9); backdrop-filter: blur(10px); display: none; justify-content: center; align-items: center; padding: 20px; z-index: 1000; }
        .modal.active { display: flex; }
        .modal-box { background: #080808; border: 1px solid #ffffff; border-radius: 20px; padding: 34px; width: 100%; max-width: 400px; text-align: center; }
        .modal-box input { width: 100%; padding: 14px; background: #000000; border: 1px solid #333333; border-radius: 10px; color: #fff; text-align: center; font-size: 15px; margin: 18px 0; outline: none; }
        .modal-box input:focus { border-color: #ffffff; }
    </style>
</head>
<body>
<div class="background"></div>
<nav>
    <a href="/" class="logo">{{ data.name }}</a>
    <ul>
        <li><a href="/">Home</a></li>
        <li><a href="/shop" class="nav-btn-store">🛒 Store</a></li>
        <li><a href="/admin" class="nav-btn-admin">⚙️ Admin</a></li>
    </ul>
</nav>

<div class="page-header">
    <h1>{{ data.name }} <span>Store</span></h1>
    <p style="color:#888888; margin-top:10px;">Unterstütze den Server und sichere dir tolle Ränge.</p>
</div>

<div class="shop-grid">
    {% for item in data.shop %}
    <div class="shop-card">
        <div>
            <span class="s-badge">{{ item.badge }}</span>
            <div class="s-name">{{ item.name }}</div>
            <div class="s-price">{{ item.price }}</div>
            <div class="s-perks">{{ item.perks }}</div>
        </div>
        <button class="buy-btn" onclick="openModal('{{ item.name }}', '{{ item.price }}')">Auswählen</button>
    </div>
    {% endfor %}
</div>

<div class="modal" id="modal">
    <div class="modal-box">
        <h2 id="mTitle" style="font-size: 20px; font-weight: 800; margin-bottom: 4px;">Paket</h2>
        <p id="mPrice" style="color: #ffffff; font-weight: 700;">0,00 €</p>
        <input type="text" placeholder="Dein Minecraft Name">
        <p style="font-size: 12px; color: #888888; margin-bottom: 20px;">Trage deinen Namen ein und öffne ein Ticket im Discord für den Sofortversand.</p>
        <div style="display: flex; gap: 10px;">
            <button class="buy-btn" style="background: rgba(255,255,255,0.1); color: #fff;" onclick="closeModal()">Abbrechen</button>
            <a href="{{ data.discord }}" target="_blank" class="buy-btn" style="text-decoration: none; display: flex; align-items: center; justify-content: center; background: #ffffff; color: #000;">Zum Discord</a>
        </div>
    </div>
</div>

<footer>© 2026 <span>{{ data.name }}</span> — Alle Rechte vorbehalten.</footer>
<script>
    function openModal(name, price) {
        document.getElementById('mTitle').innerText = name;
        document.getElementById('mPrice').innerText = price;
        document.getElementById('modal').classList.add('active');
    }
    function closeModal() { document.getElementById('modal').classList.remove('active'); }
</script>
</body>
</html>
"""

HTML_ADMIN = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Dashboard — {{ data.name }}</title>
    <style>
        """ + MASTER_CSS + """
        body { display: flex; justify-content: center; padding: 40px 20px; align-items: center; }
        .box { width: 100%; max-width: 660px; background: #080808; border: 1px solid #ffffff; border-radius: 20px; padding: 36px; box-shadow: 0 25px 50px rgba(0,0,0,0.8); }
        .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px solid #222222; }
        h2 { font-size: 18px; font-weight: 800; color: #ffffff; }
        label { display: block; font-size: 11px; font-weight: 800; color: #888888; text-transform: uppercase; margin: 14px 0 6px; }
        input[type="text"], select { width: 100%; padding: 12px; background: #000000; border: 1px solid #222222; border-radius: 10px; color: #fff; font-size: 14px; outline: none; }
        input:focus { border-color: #ffffff; }
        .toggle { display: flex; align-items: center; gap: 12px; margin-top: 18px; padding: 14px; background: #000000; border-radius: 10px; border: 1px solid #222222; }
        .btn-main { background: #ffffff; color: #000000; width: 100%; margin-top: 20px; padding: 12px; border-radius: 10px; border: none; font-weight: 800; cursor: pointer; }
        .btn-main:hover { background: #cccccc; }
        .alert { background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.3); color: #ffffff; padding: 12px; border-radius: 10px; font-size: 13px; font-weight: 700; margin-bottom: 16px; text-align: center; }
    </style>
</head>
<body>
<div class="background"></div>
<div class="box">
    <div class="header">
        <h2>⚙️ Admin Panel</h2>
        <div style="display:flex; gap:8px;">
            <a href="/" class="nav-btn-admin">Home</a>
            <a href="/shop" class="nav-btn-admin">Store</a>
            <a href="/logout" class="nav-btn-admin" style="color:#ff5555; border-color:rgba(255,85,85,0.3);">Logout</a>
        </div>
    </div>

    {% if msg %}<div class="alert">{{ msg }}</div>{% endif %}

    <form method="POST">
        <label>Server Name</label>
        <input type="text" name="name" value="{{ data.name }}" required>
        <label>Untertitel / Slogan</label>
        <input type="text" name="subtitle" value="{{ data.subtitle }}" required>
        <label>Server IP</label>
        <input type="text" name="ip" value="{{ data.ip }}" required>
        <label>Version</label>
        <input type="text" name="version" value="{{ data.version }}" required>
        <label>Discord Link</label>
        <input type="text" name="discord" value="{{ data.discord }}" required>
        <label>News-Banner</label>
        <input type="text" name="announcement" value="{{ data.announcement }}">
        <div class="toggle">
            <input type="checkbox" name="maintenance" id="maint" {% if data.maintenance %}checked{% endif %} style="width:18px; height:18px; accent-color:#ffffff;">
            <label for="maint" style="margin:0; color:#fff; text-transform:none; cursor:pointer;">Wartungsmodus aktivieren</label>
        </div>
        <button type="submit" class="btn-main">Änderungen speichern</button>
    </form>
</div>
</body>
</html>
"""

HTML_LOGIN = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Login — 4ever SMP</title>
    <style>
        """ + MASTER_CSS + """
        body { display: flex; justify-content: center; align-items: center; height: 100vh; }
        .card { background: #080808; border: 1px solid #ffffff; padding: 40px; border-radius: 20px; width: 100%; max-width: 380px; text-align: center; box-shadow: 0 25px 50px rgba(0,0,0,0.8); }
        h2 { margin-bottom: 20px; font-size: 18px; font-weight: 800; color: #ffffff; }
        input { width: 100%; padding: 14px; background: #000000; border: 1px solid #333333; border-radius: 10px; color: #fff; text-align: center; margin-bottom: 16px; outline: none; font-size: 15px; }
        input:focus { border-color: #ffffff; }
        button { width: 100%; padding: 14px; background: #ffffff; color: #000000; font-weight: 800; border: none; border-radius: 10px; cursor: pointer; }
        button:hover { background: #cccccc; }
        .err { color: #ff5555; font-size: 13px; font-weight: 700; margin-bottom: 14px; }
    </style>
</head>
<body>
<div class="background"></div>
<div class="card">
    <h2>🔒 Admin Login</h2>
    {% if error %}<div class="err">{{ error }}</div>{% endif %}
    <form method="POST">
        <input type="password" name="password" placeholder="Passwort (1234)" required autofocus>
        <button type="submit">Einloggen</button>
    </form>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_MAIN, data=site_data)

@app.route("/mods")
def mods():
    return render_template_string(HTML_MODS, data=site_data)

@app.route("/shop")
def shop():
    return render_template_string(HTML_SHOP, data=site_data)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("logged_in"):
        if request.method == "POST":
            if request.form.get("password") == ADMIN_PASSWORD:
                session["logged_in"] = True
                return redirect(url_for("admin"))
            return render_template_string(HTML_LOGIN, error="Falsches Passwort!")
        return render_template_string(HTML_LOGIN)

    msg = None
    if request.method == "POST":
        site_data["name"] = request.form.get("name", "4ever SMP")
        site_data["subtitle"] = request.form.get("subtitle", "")
        site_data["ip"] = request.form.get("ip", "")
        site_data["version"] = request.form.get("version", "")
        site_data["discord"] = request.form.get("discord", "")
        site_data["announcement"] = request.form.get("announcement", "")
        site_data["maintenance"] = True if request.form.get("maintenance") == "on" else False
        msg = "✓ Einstellungen erfolgreich aktualisiert!"

    return render_template_string(HTML_ADMIN, data=site_data, msg=msg)

@app.route("/logout")
def logout():
    session.pop("logged_in", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    port = int(os.environ.get("SERVER_PORT", os.environ.get("PORT", 8080)))
    app.run(host="0.0.0.0", port=port)
