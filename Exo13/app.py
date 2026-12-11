
# Exercice 13 - Ajout et mise à jour des personnes avec MySQL
# Cours slides 97-108 : Flask, Flask-MySQL, routes, formulaires et requêtes
# TP7 slides 32-36 : exercice 12 (ajout) et exercice 13 (mise à jour)

# Import Flask (Cours slide 97)
from flask import Flask, render_template, request, redirect
# Import du connecteur Flask-MySQL (Cours slide 98)
from flaskext.mysql import MySQL

# Création du serveur Flask (Cours slide 97)
app = Flask(__name__)
# Création du connecteur MySQL (Cours slide 99)
mysql = MySQL()

# Configuration obligatoire (Cours slides 101-102)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# Initialisation du connecteur (Cours slide 100)
mysql.init_app(app)


@app.route('/formAdd')
def formAdd():
    # Affichage du formulaire d'ajout (TP7 slide 32)
    return render_template('formAdd.html')


@app.route('/addPerson', methods=['POST'])
def doAddPerson():
    # Récupération des champs du formulaire (Cours slide 108)
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()       # Connexion à MySQL (Cours slide 108)
    cursor = conn.cursor()       # Curseur pour exécuter SQL (Cours slide 108)

    # Nouvel identifiant = maximum + 1 (TP7 slide 33)
    cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM person")
    new_id = cursor.fetchone()[0]

    # INSERT préparé : %s protège les données (Cours slide 108)
    cursor.execute(
        "INSERT INTO person VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )
    conn.commit()                # Validation de l'insertion (Cours slide 108)
    cursor.close()
    conn.close()

    return redirect('/formAdd')  # Retour au formulaire (Cours slide 109)


@app.route('/formUpdate')
def formUpdate():
    # Affichage du formulaire de mise à jour (TP7 slide 36)
    return render_template('formUpdate.html')


@app.route('/updatePerson', methods=['POST'])
def doUpdatePerson():
    person_id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()

    # UPDATE avec WHERE : modification de la bonne personne
    cursor.execute(
        "UPDATE person SET nom=%s, prenom=%s, points=%s WHERE id=%s",
        (nom, prenom, points, person_id)
    )
    conn.commit()                # Validation de la mise à jour (Cours slide 108)
    cursor.close()
    conn.close()

    return redirect('/formUpdate')


# Lancement du serveur Flask sur le port 5000 (Cours slide 97)
if __name__ == '__main__':
    app.run(port=5000, debug=True)
