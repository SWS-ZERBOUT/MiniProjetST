import json
import os
from datetime import date, datetime

# ============================================================
# CLASSES MODÈLES
# ============================================================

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
        self.titre = titre if titre else self.titre
        self.description = description if description else self.description
        self.date_limite = date_limite if date_limite else self.date_limite
        self.priorite = priorite if priorite else self.priorite
        self.categorie = categorie if categorie else self.categorie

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
        return cls(d["titre"], d["description"], d["date_limite"], d["priorite"], d["categorie"], d["terminee"])

class Publication(Tache):
    def __init__(self, titre, journal, date_limite, priorite, description="", terminee=False):
        super().__init__(titre, description, date_limite, priorite, "Publication", terminee)
        self.journal = journal
        self._maj_description()

    def _maj_description(self):
        self.description = f"Soumission au journal: {self.journal}"

    def mettre_a_jour(self, titre, journal, date_limite, priorite):
        super().mettre_a_jour(titre, self.description, date_limite, priorite, "Publication")
        self.journal = journal if journal else self.journal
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
        self.interlocuteur = interlocuteur if interlocuteur else self.interlocuteur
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
        self.avancement = int(avancement)
        self._maj_description()

    def _maj_description(self):
        self.description = f"Avancement: {self.avancement}%"
        if self.avancement >= 100:
            self.marquer_terminee()

    def mettre_a_jour(self, titre, avancement, date_limite, priorite):
        super().mettre_a_jour(titre, self.description, date_limite, priorite, "Chapitre")
        self.avancement = int(avancement) if avancement else self.avancement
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
        self.chapitres_termines = int(chapitres_termines)
        self.total_chapitres = max(1, int(total_chapitres))
        self._maj_description()

    def _maj_description(self):
        avancement = self.calculer_avancement()
        self.description = f"Chapitres terminés: {self.chapitres_termines}/{self.total_chapitres} ({avancement}%)"
        if avancement >= 100:
            self.marquer_terminee()

    def mettre_a_jour(self, titre, chapitres_termines, total_chapitres, date_limite, priorite):
        super().mettre_a_jour(titre, self.description, date_limite, priorite, "Thèse")
        self.chapitres_termines = int(chapitres_termines) if chapitres_termines else self.chapitres_termines
        self.total_chapitres = max(1, int(total_chapitres)) if total_chapitres else self.total_chapitres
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

# ============================================================
# GESTION DES DONNÉES (JSON)
# ============================================================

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
                return [dict_to_tache(d) for d in data]
        except json.JSONDecodeError:
            return []
    return []

def sauvegarder_donnees(taches_obj_list):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump([t.to_dict() for t in taches_obj_list], f, indent=4, ensure_ascii=False)

# ============================================================
# INTERFACE LIGNE DE COMMANDE (CLI)
# ============================================================

def afficher_tache(index, t):
    statut = "[X]" if t.terminee else "[ ]"
    type_t = type(t).__name__
    print(f"{index}. {statut} {t.titre} | Type: {type_t} | Cat: {t.categorie} | Prio: {t.priorite} | Échéance: {t.date_limite}")
    print(f"   -> Détails: {t.description}")
    if isinstance(t, (Chapitre, These)):
        print(f"   -> Avancement: {t.calculer_avancement()}%")
    print("-" * 60)

def menu_principal():
    taches = charger_donnees()
    
    while True:
        restantes = len([t for t in taches if not t.terminee])
        print("\n" + "="*60)
        print("🎓 GESTIONNAIRE DE TACHES POUR DOCTORANTS")
        print(f"📊 Tâches restantes : {restantes} / {len(taches)}")
        print("="*60)
        print("1. Ajouter une tâche")
        print("2. Supprimer une tâche")
        print("3. Afficher toutes les tâches")
        print("4. Afficher par priorité")
        print("5. Afficher par catégorie")
        print("6. Afficher les tâches d'aujourd'hui")
        print("7. Rechercher par mot-clé")
        print("8. Marquer une tâche comme terminée")
        print("9. Modifier une tâche")
        print("10. Quitter")
        print("="*60)
        
        choix = input("Votre choix (1-10) : ")
        
        if choix == '1':
            print("\n--- AJOUTER UNE TÂCHE ---")
            print("Types: 1.Standard  2.Publication  3.Réunion  4.Chapitre  5.Thèse")
            type_choix = input("Choix du type (1-5) : ")
            titre = input("Titre : ")
            date_limite = input("Date limite (YYYY-MM-DD) : ")
            priorite = input("Priorité (Basse/Moyenne/Haute) : ")
            
            if type_choix == '1':
                cat = input("Catégorie : ")
                desc = input("Description : ")
                t = Tache(titre, desc, date_limite, priorite, cat)
            elif type_choix == '2':
                journal = input("Nom du journal : ")
                t = Publication(titre, journal, date_limite, priorite)
            elif type_choix == '3':
                interlocuteur = input("Interlocuteur : ")
                t = Reunion(titre, interlocuteur, date_limite, priorite)
            elif type_choix == '4':
                avancement = input("Avancement (%) : ")
                t = Chapitre(titre, avancement, date_limite, priorite)
            elif type_choix == '5':
                chap_term = input("Chapitres terminés : ")
                chap_tot = input("Total chapitres : ")
                t = These(titre, chap_term, chap_tot, date_limite, priorite)
            else:
                print("Choix invalide.")
                continue
                
            taches.append(t)
            sauvegarder_donnees(taches)
            print("✅ Tâche ajoutée avec succès !")

        elif choix == '2':
            print("\n--- SUPPRIMER UNE TÂCHE ---")
            for i, t in enumerate(taches): afficher_tache(i, t)
            try:
                idx = int(input("Index de la tâche à supprimer : "))
                taches.pop(idx)
                sauvegarder_donnees(taches)
                print("🗑️ Tâche supprimée.")
            except (ValueError, IndexError):
                print("❌ Index invalide.")

        elif choix == '3':
            print("\n--- TOUTES LES TÂCHES ---")
            for i, t in enumerate(taches): afficher_tache(i, t)

        elif choix == '4':
            prio = input("\nQuelle priorité afficher ? (Basse/Moyenne/Haute) : ")
            for i, t in enumerate(taches):
                if t.priorite.lower() == prio.lower(): afficher_tache(i, t)

        elif choix == '5':
            cat = input("\nQuelle catégorie afficher ? : ")
            for i, t in enumerate(taches):
                if t.categorie.lower() == cat.lower(): afficher_tache(i, t)

        elif choix == '6':
            print("\n--- TÂCHES DU JOUR ---")
            aujourdhui = str(date.today())
            trouve = False
            for i, t in enumerate(taches):
                if t.date_limite == aujourdhui:
                    afficher_tache(i, t)
                    trouve = True
            if not trouve:
                print("🎉 Aucune tâche pour aujourd'hui !")

        elif choix == '7':
            mot = input("\nMot-clé à rechercher : ").lower()
            for i, t in enumerate(taches):
                if mot in t.titre.lower() or mot in t.description.lower():
                    afficher_tache(i, t)

        elif choix == '8':
            for i, t in enumerate(taches): 
                if not t.terminee: afficher_tache(i, t)
            try:
                idx = int(input("Index de la tâche à terminer : "))
                taches[idx].marquer_terminee()
                sauvegarder_donnees(taches)
                print("✅ Tâche marquée comme terminée.")
            except (ValueError, IndexError):
                print("❌ Index invalide.")

        elif choix == '9':
            for i, t in enumerate(taches): afficher_tache(i, t)
            try:
                idx = int(input("Index de la tâche à modifier : "))
                t_obj = taches[idx]
                print("Laissez vide pour conserver la valeur actuelle.")
                nv_titre = input(f"Nouveau titre ({t_obj.titre}) : ")
                nv_date = input(f"Nouvelle date limite ({t_obj.date_limite}) : ")
                nv_prio = input(f"Nouvelle priorité ({t_obj.priorite}) : ")

                if isinstance(t_obj, Publication):
                    nv_journal = input(f"Nouveau journal ({t_obj.journal}) : ")
                    t_obj.mettre_a_jour(nv_titre, nv_journal, nv_date, nv_prio)
                elif isinstance(t_obj, Reunion):
                    nv_interlocuteur = input(f"Nouvel interlocuteur ({t_obj.interlocuteur}) : ")
                    t_obj.mettre_a_jour(nv_titre, nv_interlocuteur, nv_date, nv_prio)
                elif isinstance(t_obj, Chapitre):
                    nv_avancement = input(f"Nouvel avancement ({t_obj.avancement}%) : ")
                    t_obj.mettre_a_jour(nv_titre, nv_avancement, nv_date, nv_prio)
                elif isinstance(t_obj, These):
                    nv_chap_term = input(f"Chapitres terminés ({t_obj.chapitres_termines}) : ")
                    nv_chap_tot = input(f"Total chapitres ({t_obj.total_chapitres}) : ")
                    t_obj.mettre_a_jour(nv_titre, nv_chap_term, nv_chap_tot, nv_date, nv_prio)
                else:
                    nv_cat = input(f"Nouvelle catégorie ({t_obj.categorie}) : ")
                    nv_desc = input(f"Nouvelle description ({t_obj.description}) : ")
                    t_obj.mettre_a_jour(nv_titre, nv_desc, nv_date, nv_prio, nv_cat)

                sauvegarder_donnees(taches)
                print("✅ Tâche modifiée.")
            except (ValueError, IndexError):
                print("❌ Erreur lors de la modification.")

        elif choix == '10':
            print("Au revoir !")
            break
        else:
            print("❌ Choix invalide. Veuillez réessayer.")

if __name__ == "__main__":
    menu_principal()