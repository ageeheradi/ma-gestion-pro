from flask import Flask, render_template_string, request, redirect, session
import datetime

app = Flask(__name__)
app.secret_key = "goma_secret_243"

# CONFIGURATION
MOT_DE_PASSE = "1234"
CLE_DE_SECOURS = "GOMA2024"

HTML_BASE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #f0f2f5; margin: 0; padding: 20px; }
        .card { background: white; border-radius: 15px; padding: 20px; max-width: 500px; margin: auto; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
        .total-box { background: #1a73e8; color: white; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px; }
        input { width: 100%; padding: 12px; margin: 8px 0; border: 1px solid #ddd; border-radius: 8px; box-sizing: border-box; }
        .btn { width: 100%; padding: 12px; background: #1a73e8; color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; }
        .btn-delete { background: #ff4d4d; color: white; border: none; padding: 5px 10px; border-radius: 5px; cursor: pointer; font-size: 12px; }
        table { width: 100%; margin-top: 20px; border-collapse: collapse; }
        td { padding: 10px; border-bottom: 1px solid #eee; }
        .price { font-weight: bold; color: #2e7d32; }
    </style>
</head>
<body>
    <div class="card">
        {{ content | safe }}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    if not session.get('logged_in'):
        login_html = '''
            <h2 style="text-align:center">🔐 Connexion</h2>
            <form method="POST" action="/login">
                <input type="password" name="password" placeholder="Mot de passe" required>
                <button type="submit" class="btn">Entrer</button>
            </form>
            <p style="text-align:center; margin-top:15px;"><a href="/recuperer">Mot de passe oublié ?</a></p>
        '''
        return render_template_string(HTML_BASE, content=login_html)
    
    try:
        with open("ventes.txt", "r") as f:
            ventes = f.readlines()
    except: ventes = []
    
    # CALCUL AUTOMATIQUE
    total = 0
    for v in ventes:
        if '|' in v:
            try:
                prix_str = v.split('|')[2].replace('$', '').strip()
                total += int(prix_str)
            except: continue

    dashboard_html = f'''
        <div class="total-box">
            <span style="font-size: 14px; opacity: 0.9;">CHIFFRE D'AFFAIRES TOTAL</span>
            <h1 style="margin: 5px 0;">{total} $</h1>
        </div>
        
        <form method="POST" action="/ajouter">
            <input type="text" name="produit" placeholder="Nom de l'article" required>
            <input type="number" name="prix" placeholder="Prix ($)" required>
            <button type="submit" class="btn">➕ Enregistrer la vente</button>
        </form>

        <table>
            {''.join([f"<tr><td>{v.split('|')[0]}<br>{v.split('|')[1]}</td><td class='price'>{v.split('|')[2]}</td><td><a href='/supprimer/{loop_idx}'><button class='btn-delete'>❌</button></a></td></tr>" for loop_idx, v in enumerate(ventes)])}
        </table>
        <br><center><a href="/logout" style="color:gray; font-size:12px;">Se déconnecter</a></center>
    '''
    return render_template_string(HTML_BASE, content=dashboard_html)

@app.route('/login', methods=['POST'])
def login():
    if request.form.get('password') == MOT_DE_PASSE:
        session['logged_in'] = True
    return redirect('/')

@app.route('/recuperer', methods=['GET', 'POST'])
def recuperer():
    if request.method == 'POST':
        if request.form.get('cle') == CLE_DE_SECOURS:
            session['logged_in'] = True
            return redirect('/')
    return render_template_string(HTML_BASE, content="<h2>🔑 Secours</h2><form method='POST'><input name='cle' placeholder='Clé admin'><button class='btn'>Vérifier</button></form>")

@app.route('/ajouter', methods=['POST'])
def ajouter():
    if session.get('logged_in'):
        p, v = request.form.get('produit'), request.form.get('prix')
        d = datetime.datetime.now().strftime("%d/%m")
        with open("ventes.txt", "a") as f:
            f.write(f"{d} | {p} | {v}$\n")
    return redirect('/')

@app.route('/supprimer/<int:index>')
def supprimer(index):
    if session.get('logged_in'):
        with open("ventes.txt", "r") as f:
            lignes = f.readlines()
        if 0 <= index < len(lignes):
            lignes.pop(index) # On enlève la ligne choisie
        with open("ventes.txt", "w") as f:
            f.writelines(lignes)
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

