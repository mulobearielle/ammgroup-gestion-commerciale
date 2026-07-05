# AMMGROUP — Gestion commerciale

Application de bureau développée en Python avec Tkinter et SQLite dans le cadre de l'examen final de Programmation Orientée Objet.

## Fonctionnalités

- tableau de bord avec indicateurs et commandes récentes ;
- enregistrement et consultation des clients ;
- validation du téléphone : uniquement 7 à 15 chiffres ;
- gestion des produits et du stock ;
- réapprovisionnement d'un produit ;
- création d'une commande avec plusieurs produits ;
- contrôle automatique du stock ;
- calcul des frais de livraison et de manutention ;
- suivi du statut d'une commande ;
- restauration du stock lors de l'annulation ;
- persistance locale avec SQLite.

## Concepts POO appliqués

- encapsulation avec attributs privés et propriétés ;
- héritage sur trois niveaux : `Person -> Employee -> SalesAgent` ;
- abstraction avec `ABC` et `@abstractmethod` ;
- polymorphisme avec les méthodes communes des personnes ;
- exceptions personnalisées ;
- pattern Composite pour calculer les lignes de commande ;
- pattern Decorator pour ajouter les frais de livraison et de manutention.

## Lancement sous Windows

### Méthode rapide

Double-cliquer sur :

```text
lancer.bat
```

### Depuis PowerShell

```powershell
cd chemin\vers\ammgroup_poo_v2
python main.py
```

Si `python` n'est pas reconnu :

```powershell
py main.py
```

## Tests

Depuis la racine du projet :

```powershell
python -m unittest discover -s tests -v
```

## Structure principale

```text
ammgroup_poo_v2/
├── main.py
├── config.py
├── database/
├── exceptions/
├── models/
├── patterns/
├── services/
├── tests/
├── ui/
└── data/
```

La base de données est créée automatiquement dans `data/ammgroup.db`.

## Cycle de traitement d'une commande (version 3)

Une commande ne rejoint pas immédiatement l'historique.

1. **EN_ATTENTE** : elle vient d'être créée et le stock est réservé.
2. **VALIDEE** : un utilisateur confirme qu'elle est prête à être livrée.
3. **LIVREE** : la livraison est confirmée ; la commande apparaît alors dans
   l'onglet **Historique des livraisons**.
4. **ANNULEE** : la commande disparaît des commandes à traiter et les quantités
   réservées sont remises en stock.

Dans l'interface **Commandes**, sélectionnez une ligne dans l'onglet
**Commandes à traiter**, cliquez d'abord sur **Valider la commande**, puis sur
**Confirmer la livraison** lorsque la livraison a réellement eu lieu.


## Version 4 — ergonomie de la commande

- bouton **ENREGISTRER LA COMMANDE** toujours visible sous le panier ;
- séparation claire entre l'ajout au panier et l'enregistrement SQLite ;
- actions de suivi activées selon l'état de la commande ;
- une commande `EN_ATTENTE` peut être validée ou annulée ;
- une commande `VALIDEE` peut être livrée ou annulée ;
- une commande ne rejoint l'historique qu'au statut `LIVREE`.
