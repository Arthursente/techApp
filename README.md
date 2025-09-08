
# OrderApp - Gestion des interventions à domicile

Ce projet Symfony permet de gérer les interventions de maintenance à domicile (création, suivi, impression, etc.).


## Prérequis
- PHP >= 8.2
- Composer >= 2.8
- MySQL (via XAMPP ou WAMP)


## Installation
1. Cloner le dépôt :
   git clone <url-de-votre-depot.git>
2. Aller dans le dossier du projet :
   cd orderapp-master
3. Installer les dépendances PHP :
   composer install
4. Configurer la base de données dans le fichier .env (exemple pour MySQL/XAMPP) :
   DATABASE_URL="mysql://root:@127.0.0.1:3306/orderapp"
5. Créer la base de données et les tables :
   php bin/console doctrine:database:create
   php bin/console doctrine:schema:update --force
6. Lancer le serveur de développement Symfony :
   php -S localhost:8000 -t public


## Utilisation
- Accéder à l’application sur : http://localhost:8000
- Créer, modifier et imprimer des interventions depuis l’interface web.


## Commandes utiles Doctrine
- Créer la base : php bin/console doctrine:database:create
- Mettre à jour le schéma : php bin/console doctrine:schema:update --force
- Charger des fixtures (optionnel) : php bin/console doctrine:fixtures:load


## Fonctionnalités principales
- Tableau de bord des interventions
- Création et édition d’interventions
- Impression de fiche d’intervention


## Bonnes pratiques
- Utiliser les FormType Symfony pour la sécurité et la validation
- Ne pas versionner le dossier /vendor
- Ajouter des tests unitaires et fonctionnels
- Mettre en place des messages flash et session pour l’utilisateur

## Licence
- Open Source
