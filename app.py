# ==========================================================================
# Application Flask + MySQL (TP7)
# Application issue du TP6 : les personnes sont maintenant persistées en MySQL
# Références Cours : Slides 97-108 (Flask/MySQL)
# Références TP    : Exercices 12 à 16 (Slides 32 à 49)
# Base obligatoire  : db_persons / Table obligatoire : person
# ==========================================================================

# Importation des fonctions Flask (Cours Slide 97)
from flask import Flask, render_template, request, redirect
# Importation du connecteur Flask-MySQL (Cours Slide 98)
from flaskext.mysql import MySQL

app = Flask(__name__)  # Création du serveur Flask (Cours Slide 97)
mysql = MySQL()        # Création de l'objet MySQL (Cours Slide 99)

# Paramètres obligatoires de connexion (Cours Slides 101-102)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

mysql.init_app(app)  # Liaison de MySQL à l'application (Cours Slide 100)


def get_db():
    """Ouvre une connexion à db_persons (Cours Slide 108)."""
    return mysql.connect()


def lire_personnes():
    """Lit toutes les personnes dans l'ordre croissant de leur id (TP Slide 48)."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nom, prenom, points FROM person ORDER BY id")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data


# ==========================================================================
# Exercice 16 : Page d'accueil du mini-CRUD complet
# ==========================================================================
@app.route('/')
def index():
    # Sélection des données avec un curseur MySQL (Cours Slide 103)
    data = lire_personnes()

    # Calcul dynamique du nombre de lignes (TP6/Cours Slides 38, 41)
    nb_lignes = len(data)
    # Calcul dynamique du total des points (TP6/Cours Slides 38, 41)
    total_points = sum((row[3] or 0) for row in data)

    # Injection des données dans le template Jinja2 (Cours Slide 104)
    return render_template(
        'index.html',
        data=data,
        nb_lignes=nb_lignes,
        lignes=nb_lignes,
        total_points=total_points,
        total=total_points
    )


# ==========================================================================
# Exercice 12 : Ajout d'une personne
# ==========================================================================
@app.route('/formAdd')
def formAdd():
    # Affichage du formulaire (Cours Slide 107)
    return render_template('formAdd.html')


@app.route('/addPerson', methods=['POST'])
def doAddPerson():
    # Récupération des données envoyées par la méthode POST (Cours Slide 108)
    nom = request.form.get('valNom', request.form.get('nom', '')).strip()
    prenom = request.form.get('valPrenom', request.form.get('prenom', '')).strip()
    points = float(request.form.get('valPoints', request.form.get('points')))

    conn = get_db()
    cursor = conn.cursor()

    # Génération du nouvel id avec MAX (TP7 Slide 33)
    cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM person")
    new_id = cursor.fetchone()[0]

    # Requête préparée avec %s pour éviter les injections SQL (Cours Slide 108)
    cursor.execute(
        "INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )
    conn.commit()  # Validation de l'insertion (Cours Slide 108)
    cursor.close()
    conn.close()

    return redirect('/')  # Retour à la liste (Cours Slide 109)


# ==========================================================================
# Exercice 13 : Mise à jour d'une personne
# ==========================================================================
@app.route('/formUpdate')
@app.route('/formUpdate/<int:person_id>')
def formUpdate(person_id=None):
    person = None

    # Si un id est fourni, on charge la personne à modifier (TP7 Slide 36)
    if person_id is not None:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nom, prenom, points FROM person WHERE id = %s",
            (person_id,)
        )
        person = cursor.fetchone()
        cursor.close()
        conn.close()

    return render_template('formUpdate.html', person=person)


@app.route('/updatePerson', methods=['POST'])
@app.route('/updatePersons', methods=['POST'])
def doUpdatePerson():
    # Récupération des champs du formulaire de modification (Cours Slide 108)
    person_id = int(request.form.get('valId', request.form.get('id')))
    nom = request.form.get('valNom', request.form.get('nom', '')).strip()
    prenom = request.form.get('valPrenom', request.form.get('prenom', '')).strip()
    points = float(request.form.get('valPoints', request.form.get('points')))

    conn = get_db()
    cursor = conn.cursor()

    # Mise à jour avec WHERE pour modifier uniquement la bonne personne
    cursor.execute(
        "UPDATE person SET nom = %s, prenom = %s, points = %s WHERE id = %s",
        (nom, prenom, points, person_id)
    )
    conn.commit()  # Validation de la mise à jour (Cours Slide 108)
    cursor.close()
    conn.close()

    return redirect('/')


# ==========================================================================
# Exercice 14 : Suppression d'une ou plusieurs personnes
# ==========================================================================
@app.route('/formDelete')
def formDelete():
    # Affichage du formulaire de suppression (Cours Slide 107)
    return render_template('formDelete.html')


@app.route('/deletePerson', methods=['POST'])
def deletePerson():
    conn = get_db()
    cursor = conn.cursor()

    # Acceptation du champ id du formulaire TP7 (name="valId")
    single_id = request.form.get('valId', request.form.get('id'))
    # Acceptation aussi des cases cochées du tableau (name="ids")
    selected_ids = request.form.getlist('ids')
    if not selected_ids:
        selected_ids = request.form.getlist('id')

    ids = selected_ids if selected_ids else ([single_id] if single_id else [])

    if ids:
        placeholders = ','.join(['%s'] * len(ids))
        cursor.execute(
            f"DELETE FROM person WHERE id IN ({placeholders})",
            tuple(ids)
        )
        conn.commit()  # Validation de la suppression (Cours Slide 108)

    cursor.close()
    conn.close()
    return redirect('/')


# ==========================================================================
# Exercice 15 : Affichage des données au format JSON
# ==========================================================================
@app.route('/dataJson')
@app.route('/dateJson')
def dataJson():
    data = lire_personnes()

    # Transformation des lignes SQL en dictionnaires (TP7/Cours Slide 33)
    persons_list = [
        {"id": row[0], "nom": row[1], "prenom": row[2], "points": row[3]}
        for row in data
    ]

    payload = {
        "data": persons_list,
        "lignes": len(persons_list),
        "points": sum((person["points"] or 0) for person in persons_list)
    }

    # Affichage formaté dans le template Jinja2 (TP7 Exercice 15)
    return render_template(
        'dataJson.html',
        persons=persons_list,
        data=persons_list,
        json_data=payload
    )


if __name__ == '__main__':
    # Lancement du serveur sur le port 5001 (Cours Slide 97)
    app.run(debug=True, port=5001)
