# 🎓 Gestionnaire de Tâches pour Doctorants

Ce projet est un système de gestion de tâches (To-Do List) spécialement conçu pour les besoins d'un doctorant (recherche, rédaction, réunions, publications). Il a été développé en Python en respectant les principes de la Programmation Orientée Objet (POO).

---

## 🛠️ Installation et Prérequis

1.  Assurez-vous d'avoir Python installé.
2.  Installez Streamlit (pour la version bonus) :
    ```bash
    pip install streamlit
    ```

---

## 💻 Version CLI (Standard) : `app.py`

Il s'agit de la version principale répondant strictement aux exigences du cahier des charges (mode commande).

### Comment l'exécuter ?
Dans votre terminal, lancez :
```bash
python app.py
```

### Options disponibles :
Le menu interactif permet de :
* **Ajouter** des tâches spécifiques (Publication, Réunion, Chapitre, Thèse).
* **Supprimer** une tâche par son index.
* **Afficher** la liste complète ou filtrer par **priorité**, **catégorie** ou **date du jour**.
* **Rechercher** une tâche par mot-clé (titre ou description).
* **Modifier** une tâche existante.
* **Suivre l'avancement** dynamique des chapitres et de la thèse globale.

> 📂 **Preuves de fonctionnement :** Consultez le dossier `/Screenshots_CLI` pour voir les captures d'écran des tests de cette version.

---

## 🌟 Version Web - Bonus : `stapp.py`

Pour offrir une expérience utilisateur plus moderne, une version interface graphique a été réalisée avec le framework **Streamlit**.

### Comment l'exécuter ?
Dans votre terminal, lancez :
```bash
streamlit run stapp.py
```

### Avantages et Options :
* **Tableau de bord visuel :** Visualisation immédiate du nombre de tâches restantes via des métriques.
* **Gestion intuitive :** Utilisation de formulaires, de curseurs (sliders) pour l'avancement et de sélecteurs de date.
* **Design adaptatif :** Mise en évidence des priorités par des codes couleurs (🔴 Haute, 🟡 Moyenne, 🟢 Basse).
* **Persistance des données :** Les deux versions (CLI et Web) partagent le même fichier `tasks_db.json`. Vous pouvez donc passer de l'une à l'autre sans perdre vos données.

> 📂 **Preuves de fonctionnement :** Consultez le dossier `/Screenshots_Webapps` pour visualiser l'interface graphique.

---

## 📁 Structure des fichiers
* `app.py` : Application en mode commande (CLI).
* `stapp.py` : Application Web (Streamlit).
* `tasks_db.json` : Base de données au format JSON.
* `/Screenshots_CLI` : Captures d'écran de la version terminal.
* `/Screenshots_Webapps` : Captures d'écran de la version Web.

---

**Développé par Samy Walid ZERBOUT**