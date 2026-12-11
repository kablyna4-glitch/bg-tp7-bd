# Importation de Flask : création du serveur Web et des pages dynamiques.
# render_template charge un fichier HTML depuis le dossier templates.
# request permet de récupérer les données du formulaire POST.
# redirect permet de revenir vers une autre route Flask.
# Cours Slide 97.
from flask import Flask, render_template, request, redirect

# Importation du connecteur Flask-MySQL (Cours Slide 98).
# Ce module permet à l'application Flask de communiquer avec MySQL.
from flaskext.mysql import MySQL

# Création de l'application Flask (Cours Slide 97).
app = Flask(__name__)

# Création de l'instance du connecteur MySQL (Cours Slide 99).
mysql = MySQL()

# Paramètres de connexion obligatoires (Cours Slides 101-102).
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# Association du connecteur MySQL à l'application Flask (Cours Slide 100).
mysql.init_app(app)



# Route /formAdd : affichage du formulaire d'ajout
# TP7 Slide 32 : la méthode GET affiche formAdd.html.

@app.route('/formAdd')
def formAdd():
    # render_template génère la page HTML à partir du template Jinja2.
    return render_template('formAdd.html')


# Route /addPerson : réception puis insertion des données du formulaire
# Cours Slide 108 : lecture des valeurs POST, connexion, INSERT et commit.

@app.route('/addPerson', methods=['POST'])
def doAddPerson():
    # Récupération des champs HTML envoyés avec la méthode POST.
    # Les names doivent correspondre exactement aux formulaires HTML.
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # Ouverture d'une connexion vers la base db_persons.
    conn = mysql.connect()

    # Création du curseur permettant d'exécuter les requêtes SQL.
    cursor = conn.cursor()

    # Recherche du prochain identifiant disponible.
    # COALESCE(MAX(id), 0) évite une erreur lorsque la table est vide.
    # TP7 Slide 33 : ajouter 1 au plus grand identifiant existant.
    cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM person")
    new_id = cursor.fetchone()[0]

    # Requête préparée INSERT.
    # Les symboles %s permettent d'envoyer les valeurs séparément du SQL.
    # Cette pratique évite les injections SQL.
    cursor.execute(
        "INSERT INTO person VALUES (%s, %s, %s, %s)",
        (new_id, nom, prenom, points)
    )

    # Validation de la modification dans la base de données.
    conn.commit()

    # Fermeture du curseur puis de la connexion pour libérer les ressources.
    cursor.close()
    conn.close()

    # Redirection vers le formulaire d'ajout après insertion.
    # Cours Slide 109 : réponse HTTP envoyée après l'action.
    return redirect('/formAdd')


# Point d'entrée du programme (Cours Slide 97).
# Debug=True permet le rechargement automatique pendant le développement.
# Port=5000 évite le conflit avec les applications utilisant le port 5001.
if __name__ == '__main__':
    app.run(port=5000, debug=True)
