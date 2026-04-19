import streamlit as st
import json
import os
from datetime import date, datetime


# CLASSES MODÈLES

class Tache:
    def __init__(self, titre, description, date_limite, priorite, categorie, terminee=False):
        self.titre = titre
        self.description = description
        self.date_limite = date_limite
        self.priorite = priorite
        self.categorie = categorie
        self.terminee = terminee

    def marquer_terminee(self):
        self.terminee = True

    def calculer_avancement(self):
        return 100 if self.terminee else 0
        
    def mettre_a_jour(self, titre, description, date_limite, priorite, categorie):
        self.titre = titre
        self.description = description
        self.date_limite = date_limite
        self.priorite = priorite
        self.categorie = categorie

    def to_dict(self):
        return {
            "titre": self.titre,
            "description": self.description,
            "date_limite": self.date_limite,
            "priorite": self.priorite,
            "categorie": self.categorie,
            "terminee": self.terminee,
            "type": "Tache"
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            d["titre"], d["description"], d["date_limite"],
            d["priorite"], d["categorie"], d["terminee"]
        )


class Publication(Tache):
    def __init__(self, titre, journal, date_limite, priorite, description="", terminee=False):
        super().__init__(titre, description, date_limite, priorite, "Publication", terminee)
        self.journal = journal
        self._maj_description()

    def _maj_description(self):
        self.description = f"Soumission au journal: {self.journal}"

    def mettre_a_jour(self, titre, journal, date_limite, priorite):
        super().mettre_a_jour(titre, self.description, date_limite, priorite, "Publication")
        self.journal = journal
        self._maj_description()

    def to_dict(self):
        d = super().to_dict()
        d["journal"] = self.journal
        d["type"] = "Publication"
        return d

    @classmethod
    def from_dict(cls, d):
        return cls(d["titre"], d.get("journal", ""), d["date_limite"], d["priorite"], d.get("description", ""), d["terminee"])


class Reunion(Tache):
    def __init__(self, titre, interlocuteur, date_limite, priorite, description="", terminee=False):
        super().__init__(titre, description, date_limite, priorite, "Réunion", terminee)
        self.interlocuteur = interlocuteur
        self._maj_description()

    def _maj_description(self):
        self.description = f"Réunion avec: {self.interlocuteur}"

    def mettre_a_jour(self, titre, interlocuteur, date_limite, priorite):
        super().mettre_a_jour(titre, self.description, date_limite, priorite, "Réunion")
        self.interlocuteur = interlocuteur
        self._maj_description()

    def to_dict(self):
        d = super().to_dict()
        d["interlocuteur"] = self.interlocuteur
        d["type"] = "Réunion"
        return d

    @classmethod
    def from_dict(cls, d):
        return cls(d["titre"], d.get("interlocuteur", ""), d["date_limite"], d["priorite"], d.get("description", ""), d["terminee"])


class Chapitre(Tache):
    def __init__(self, titre, avancement, date_limite, priorite, description="", terminee=False):
        super().__init__(titre, description, date_limite, priorite, "Chapitre", terminee)
        self.avancement = avancement
        self._maj_description()

    def _maj_description(self):
        self.description = f"Avancement: {self.avancement}%"
        if self.avancement == 100:
            self.marquer_terminee()

    def mettre_a_jour(self, titre, avancement, date_limite, priorite):
        super().mettre_a_jour(titre, self.description, date_limite, priorite, "Chapitre")
        self.avancement = avancement
        self._maj_description()

    def calculer_avancement(self):
        return self.avancement

    def to_dict(self):
        d = super().to_dict()
        d["avancement"] = self.avancement
        d["type"] = "Chapitre"
        return d

    @classmethod
    def from_dict(cls, d):
        return cls(d["titre"], d.get("avancement", 0), d["date_limite"], d["priorite"], d.get("description", ""), d["terminee"])


class These(Tache):
    def __init__(self, titre, chapitres_termines, total_chapitres, date_limite, priorite, description="", terminee=False):
        super().__init__(titre, description, date_limite, priorite, "Thèse", terminee)
        self.chapitres_termines = chapitres_termines
        self.total_chapitres = max(1, total_chapitres) # Éviter division par zéro
        self._maj_description()

    def _maj_description(self):
        avancement = self.calculer_avancement()
        self.description = f"Chapitres terminés: {self.chapitres_termines}/{self.total_chapitres} ({avancement}%)"
        if avancement == 100:
            self.marquer_terminee()

    def mettre_a_jour(self, titre, chapitres_termines, total_chapitres, date_limite, priorite):
        super().mettre_a_jour(titre, self.description, date_limite, priorite, "Thèse")
        self.chapitres_termines = chapitres_termines
        self.total_chapitres = max(1, total_chapitres)
        self._maj_description()

    def calculer_avancement(self):
        return int((self.chapitres_termines / self.total_chapitres) * 100)

    def to_dict(self):
        d = super().to_dict()
        d["chapitres_termines"] = self.chapitres_termines
        d["total_chapitres"] = self.total_chapitres
        d["type"] = "Thèse"
        return d

    @classmethod
    def from_dict(cls, d):
        return cls(d["titre"], d.get("chapitres_termines", 0), d.get("total_chapitres", 1), d["date_limite"], d["priorite"], d.get("description", ""), d["terminee"])



# GESTION DES DONNÉES (JSON)

DB_FILE = "tasks_db.json"

def dict_to_tache(d):
    type_ = d.get("type", "Tache")
    if type_ == "Publication": return Publication.from_dict(d)
    elif type_ == "Réunion": return Reunion.from_dict(d)
    elif type_ == "Chapitre": return Chapitre.from_dict(d)
    elif type_ == "Thèse": return These.from_dict(d)
    return Tache.from_dict(d)

def charger_donnees():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                # On retourne une liste d'objets directement
                return [dict_to_tache(d) for d in data]
        except json.JSONDecodeError:
            return []
    return []

def sauvegarder_donnees(taches_obj_list):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        # On convertit les objets en dict juste pour la sauvegarde
        json.dump([t.to_dict() for t in taches_obj_list], f, indent=4, ensure_ascii=False)



# CONFIGURATION DE L'INTERFACE

st.set_page_config(page_title="Doctorant Task Manager", layout="wide", page_icon="🎓")

st.title("🎓 Système de Gestion des Tâches pour Doctorants")

# Initialiser la session state avec des OBJETS
if "tasks" not in st.session_state:
    st.session_state.tasks = charger_donnees()
if "edit_index" not in st.session_state:
    st.session_state.edit_index = None


# SIDEBAR

with st.sidebar:
    st.header("📌 Navigation")
    menu = st.radio("", [
        "📊 Tableau de bord",
        "➕ Ajouter une tâche",
        "🔍 Recherche & Filtres",
        "📅 Tâches du jour",
        "🏷️ Par catégorie",
        "⚡ Par priorité",
    ])

    st.divider()
    total = len(st.session_state.tasks)
    restantes = len([t for t in st.session_state.tasks if not t.terminee])
    terminees = total - restantes

    st.metric("📝 Tâches restantes", restantes)
    st.metric("✅ Tâches terminées", terminees)
    st.metric("📦 Total", total)



# FONCTION AFFICHAGE D'UNE TÂCHE

def afficher_tache(i, t):
    emoji_map = {"Haute": "🔴", "Moyenne": "🟡", "Basse": "🟢"}
    emoji = emoji_map.get(t.priorite, "⚪")
    statut = "✅" if t.terminee else "⏳"
    today_label = " 📅 AUJOURD'HUI" if t.date_limite == str(date.today()) else ""

    with st.expander(f"{statut} {emoji} [{t.categorie}] {t.titre}{today_label}"):

        # Mode édition
        if st.session_state.edit_index == i:
            st.markdown("### ✏️ Modifier la tâche")
            with st.form(key=f"form_edit_{i}"):
                nouveau_titre = st.text_input("Titre", value=t.titre)
                nouvelle_date = st.date_input("Date limite", value=datetime.strptime(t.date_limite, "%Y-%m-%d").date())
                nouvelle_prio = st.select_slider("Priorité", options=["Basse", "Moyenne", "Haute"], value=t.priorite)
                
                # Champs spécifiques selon le type d'objet
                if isinstance(t, Publication):
                    nouveau_journal = st.text_input("Journal", value=t.journal)
                elif isinstance(t, Reunion):
                    nouvel_interlocuteur = st.text_input("Interlocuteur", value=t.interlocuteur)
                elif isinstance(t, Chapitre):
                    nouvel_avancement = st.slider("Avancement (%)", 0, 100, value=t.avancement)
                elif isinstance(t, These):
                    col_a, col_b = st.columns(2)
                    with col_a: nv_chap_term = st.number_input("Chapitres terminés", min_value=0, value=t.chapitres_termines)
                    with col_b: nv_total_chap = st.number_input("Total chapitres", min_value=1, value=t.total_chapitres)
                else:
                    nouvelle_cat = st.text_input("Catégorie", value=t.categorie)
                    nouvelle_desc = st.text_area("Description", value=t.description)

                c1, c2 = st.columns(2)
                with c1:
                    submit_save = st.form_submit_button("💾 Sauvegarder")
                with c2:
                    submit_cancel = st.form_submit_button("❌ Annuler")

                if submit_save:
                    if isinstance(t, Publication): t.mettre_a_jour(nouveau_titre, nouveau_journal, str(nouvelle_date), nouvelle_prio)
                    elif isinstance(t, Reunion): t.mettre_a_jour(nouveau_titre, nouvel_interlocuteur, str(nouvelle_date), nouvelle_prio)
                    elif isinstance(t, Chapitre): t.mettre_a_jour(nouveau_titre, nouvel_avancement, str(nouvelle_date), nouvelle_prio)
                    elif isinstance(t, These): t.mettre_a_jour(nouveau_titre, nv_chap_term, nv_total_chap, str(nouvelle_date), nouvelle_prio)
                    else: t.mettre_a_jour(nouveau_titre, nouvelle_desc, str(nouvelle_date), nouvelle_prio, nouvelle_cat)
                    
                    sauvegarder_donnees(st.session_state.tasks)
                    st.session_state.edit_index = None
                    st.rerun()
                
                if submit_cancel:
                    st.session_state.edit_index = None
                    st.rerun()

        else:
            # Affichage normal
            col_info, col_actions = st.columns([3, 1])
            with col_info:
                st.write(f"**📝 Description :** {t.description}")
                st.write(f"**📅 Date limite :** {t.date_limite} &nbsp;|&nbsp; **⚡ Priorité :** {t.priorite} &nbsp;|&nbsp; **🏷️ Catégorie :** {t.categorie}")

                # Barre d'avancement pour Chapitre et Thèse
                avancement = t.calculer_avancement()
                if isinstance(t, (Chapitre, These)):
                    st.progress(avancement / 100, text=f"Avancement : {avancement}%")

            with col_actions:
                if not t.terminee:
                    if st.button("✅ Terminer", key=f"done_{i}"):
                        t.marquer_terminee()
                        sauvegarder_donnees(st.session_state.tasks)
                        st.rerun()
                if st.button("✏️ Modifier", key=f"edit_{i}"):
                    st.session_state.edit_index = i
                    st.rerun()
                if st.button("🗑️ Supprimer", key=f"del_{i}"):
                    st.session_state.tasks.pop(i)
                    sauvegarder_donnees(st.session_state.tasks)
                    st.rerun()



# 1. AJOUTER UNE TÂCHE

if menu == "➕ Ajouter une tâche":
    st.subheader("📝 Nouvelle tâche")
    type_tache = st.selectbox("Type de tâche", ["Standard", "Publication", "Réunion", "Chapitre", "Thèse"])

    with st.form("form_ajout"):
        col1, col2 = st.columns(2)
        with col1:
            titre = st.text_input("Titre *")
            date_limite = st.date_input("Date limite *", min_value=date.today())
        with col2:
            priorite = st.select_slider("Priorité", options=["Basse", "Moyenne", "Haute"], value="Moyenne")

        # Champs spécifiques par type
        if type_tache == "Standard":
            categorie = st.text_input("Catégorie")
            description = st.text_area("Description")
        elif type_tache == "Publication":
            journal = st.text_input("Nom du journal / conférence *")
        elif type_tache == "Réunion":
            interlocuteur = st.text_input("Interlocuteur (directeur, jury...) *")
        elif type_tache == "Chapitre":
            avancement = st.slider("Avancement (%)", 0, 100, 0)
        elif type_tache == "Thèse":
            col_a, col_b = st.columns(2)
            with col_a: chapitres_termines = st.number_input("Chapitres terminés", min_value=0, value=0)
            with col_b: total_chapitres = st.number_input("Total chapitres", min_value=1, value=6)

        submit = st.form_submit_button("✅ Enregistrer la tâche")

        if submit:
            if not titre:
                st.error("Le titre est obligatoire.")
            else:
                if type_tache == "Standard":
                    t = Tache(titre, description, str(date_limite), priorite, categorie or "Standard")
                elif type_tache == "Publication":
                    t = Publication(titre, journal, str(date_limite), priorite)
                elif type_tache == "Réunion":
                    t = Reunion(titre, interlocuteur, str(date_limite), priorite)
                elif type_tache == "Chapitre":
                    t = Chapitre(titre, avancement, str(date_limite), priorite)
                elif type_tache == "Thèse":
                    t = These(titre, chapitres_termines, total_chapitres, str(date_limite), priorite)

                st.session_state.tasks.append(t)
                sauvegarder_donnees(st.session_state.tasks)
                st.success(f"✅ Tâche « {titre} » ajoutée avec succès !")
                st.rerun()



# 2. TABLEAU DE BORD

elif menu == "📊 Tableau de bord":
    st.subheader("📋 Toutes les tâches")

    if not st.session_state.tasks:
        st.info("Aucune tâche enregistrée. Commencez par en ajouter une !")
    else:
        show_done = st.checkbox("Afficher aussi les tâches terminées", value=True)
        for i, t in enumerate(st.session_state.tasks):
            if not show_done and t.terminee:
                continue
            afficher_tache(i, t)



# 3. RECHERCHE ET FILTRES

elif menu == "🔍 Recherche & Filtres":
    st.subheader("🔍 Rechercher une tâche")
    query = st.text_input("Mot-clé (titre ou description)")

    categories = list(set(t.categorie for t in st.session_state.tasks))
    filter_cat = st.multiselect("Filtrer par catégorie", categories)
    filter_prio = st.multiselect("Filtrer par priorité", ["Basse", "Moyenne", "Haute"])

    results = st.session_state.tasks
    if query:
        results = [t for t in results if
                   query.lower() in t.titre.lower() or
                   query.lower() in t.description.lower()]
    if filter_cat:
        results = [t for t in results if t.categorie in filter_cat]
    if filter_prio:
        results = [t for t in results if t.priorite in filter_prio]

    st.markdown(f"**{len(results)} résultat(s) trouvé(s)**")
    for i, t in enumerate(st.session_state.tasks):
        if t in results:
            afficher_tache(i, t)



# 4. TÂCHES DU JOUR

elif menu == "📅 Tâches du jour":
    st.subheader(f"📅 Tâches du jour — {date.today().strftime('%d/%m/%Y')}")
    today_tasks = [(i, t) for i, t in enumerate(st.session_state.tasks)
                   if t.date_limite == str(date.today())]

    if not today_tasks:
        st.success("🎉 Aucune tâche prévue pour aujourd'hui !")
    else:
        st.warning(f"⚠️ {len(today_tasks)} tâche(s) prévue(s) aujourd'hui")
        for i, t in today_tasks:
            afficher_tache(i, t)



# 5. PAR CATÉGORIE

elif menu == "🏷️ Par catégorie":
    st.subheader("🏷️ Tâches par catégorie")
    categories = list(set(t.categorie for t in st.session_state.tasks))

    if not categories:
        st.info("Aucune tâche trouvée.")
    else:
        for cat in sorted(categories):
            taches_cat = [(i, t) for i, t in enumerate(st.session_state.tasks)
                          if t.categorie == cat]
            st.markdown(f"### 🏷️ {cat} ({len(taches_cat)} tâche(s))")
            for i, t in taches_cat:
                afficher_tache(i, t)
            st.divider()



# 6. PAR PRIORITÉ

elif menu == "⚡ Par priorité":
    st.subheader("⚡ Tâches par priorité")
    for prio, color in [("Haute", "🔴"), ("Moyenne", "🟡"), ("Basse", "🟢")]:
        taches_prio = [(i, t) for i, t in enumerate(st.session_state.tasks)
                       if t.priorite == prio and not t.terminee]
        st.markdown(f"### {color} Priorité {prio} ({len(taches_prio)} tâche(s))")
        if not taches_prio:
            st.write("_Aucune tâche._")
        for i, t in taches_prio:
            afficher_tache(i, t)
        st.divider()