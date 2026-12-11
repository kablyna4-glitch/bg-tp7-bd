# ==========================================================================
# Exercice 15 - Affichage des personnes avec Flask et MySQL
# Cours slides 97-108 : Flask, Flask-MySQL, routes, formulaires et requêtes
# TP7 slides 32-45 : exercices 12, 13, 14 et 15
# ==========================================================================

# Import des fonctions Flask (Cours slide 97)
from flask import Flask, render_template, request, redirect

# Import du connecteur Flask-MySQL (Cours slide 98)
from flaskext.mysql import MySQL

# Création du serveur Flask (Cours slide 97)
app = Flask(__name__)

# Création du connecteur MySQL (Cours slide 99)
mysql = MySQL()

# Paramètres obligatoires du serveur MySQL (Cours slides 101-102)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# Initialisation du connecteur avec Flask (Cours slide 100)
mysql.init_app(app)


# Route affichant les données enregistrées dans la base (Cours slide 103)
@app.route('/')
def index():
    conn = mysql.connect()
    cursor = conn.cursor()

    # Requête SELECT : lecture de toutes les personnes (Cours slide 103)
    cursor.execute("SELECT * FROM person")
    data = cursor.fetchall()

    cursor.close()
    conn.close()

    # Envoi des données au template Jinja2 (Cours slide 104)
    return render_template('index.html', data=data)


# Affichage du formulaire d'ajout (TP7 slide 32)
@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


# Insertion d'une personne (Cours slide 108)
@app.route('/addPerson', methods=['POST'])
def doAddPerson():
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()

    # Génération du nouvel identifiant (TP7 slide 33)
    cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM person")
    new_id = cursor.fetchone()[0]

    # Requête INSERT préparée (Cours slide 108)
    cursor.execute(
        "INSERT INTO person VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect('/')


# Affichage du formulaire de mise à jour (TP7 slide 36)
@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


# Mise à jour d'une personne (Cours slide 108)
@app.route('/updatePerson', methods=['POST'])
def doUpdatePerson():
    person_id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()

    # Requête UPDATE avec WHERE pour cibler l'identifiant (TP7 slide 37)
    cursor.execute(
        "UPDATE person SET nom=%s, prenom=%s, points=%s WHERE id=%s",
        (nom, prenom, points, person_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect('/')


# Affichage du formulaire de suppression (TP7 slide 40)
@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


# Suppression d'une personne (Cours slide 108)
@app.route('/deletePerson', methods=['POST'])
def deletePerson():
    person_id = request.form['valId']

    conn = mysql.connect()
    cursor = conn.cursor()

    # Requête DELETE avec WHERE (TP7 slide 41)
    cursor.execute("DELETE FROM person WHERE id=%s", (person_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect('/')


# Lancement du serveur Flask (Cours slide 97)
if __name__ == '__main__':
    app.run(port=5000, debug=True)
