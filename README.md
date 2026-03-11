# ⚔ CTF Vertières 1803 — Documentation Complète

## 📋 Vue d'ensemble

Challenge Web de type CTF basé sur la **Bataille de Vertières (18 novembre 1803)**.  
Difficulté : **Intermédiaire** | Catégorie : **Web Security**  
Flag final : `CTF{vertieres_victory_1803}`

---

## 🗂 Structure du projet

```
ctf-vertieres/
├── app.py                  # Application Flask principale
├── requirements.txt        # Dépendances Python
├── Dockerfile              # Image Docker
├── docker-compose.yml      # Configuration Docker Compose
├── static/
│   ├── css/
│   │   └── style.css       # Feuille de style commune
│   └── images/
│       └── vertieres.jpg   # Image de la bataille
├── templates/
│   ├── base.html           # Template de base (nav, footer)
│   ├── index.html          # Page d'accueil historique
│   ├── login.html          # Page de connexion
│   ├── dashboard.html      # Tableau de bord utilisateur
│   ├── report.html         # Affichage des rapports de bataille
│   ├── unauthorized.html   # Page d'accès refusé (403)

```

---

## 🚀 Lancement avec Docker (recommandé)

### Prérequis
- Docker Desktop (Windows/Mac) ou Docker + Docker Compose (Linux)

### Lancement

```bash
cd ctf-vertieres
docker-compose up --build
```

Le serveur démarre sur **http://localhost:5000**

### Commandes utiles

```bash
docker-compose down           # Arrêter
docker-compose up --build     # Relancer après modification
docker logs ctf-vertieres     # Voir les logs
```

### Lancement sur Ubuntu VPS

```bash
sudo apt update && sudo apt install docker.io docker-compose -y
docker-compose up --build -d
```

Accessible sur **http://IP-VPS:5000**

---


*In memoriam — Bataille de Vertières, 18 novembre 1803.*  
*"En avant ! En avant !" — Général François Capois-La-Mort*

*Christerlin Joseph*