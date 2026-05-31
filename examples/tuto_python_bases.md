---
title: "Python pour Débutants — Variables, Fonctions & Classes"
theme: code
level: debutant
tags: [python, programmation, bases, fonctions, POO]
author: NavetteInfo
date: 2026-05-30
---

# Python pour Débutants — Variables, Fonctions & Classes

## Les variables en Python

Python est un langage à **typage dynamique** : pas besoin de déclarer le type d'une variable.

```python
# Types de base
nom = "Alice"          # str
age = 25               # int
taille = 1.72          # float
actif = True           # bool

# Vérifier le type
print(type(nom))       # <class 'str'>
```

## Les fonctions

Une fonction regroupe du code réutilisable. En Python, elle se définit avec le mot-clé `def`.

```python
def saluer(prenom: str, titre: str = "Dr.") -> str:
    """Retourne un message de salutation."""
    return f"Bonjour, {titre} {prenom} !"

# Appel
message = saluer("Martin")
print(message)  # Bonjour, Dr. Martin !
```

### Fonctions lambda

```python
# Fonction anonyme sur une ligne
double = lambda x: x * 2
print(double(7))  # 14

# Utilisées souvent avec map / filter
nombres = [1, 2, 3, 4, 5]
pairs = list(filter(lambda n: n % 2 == 0, nombres))
```

## Les classes et objets

La **programmation orientée objet** (POO) organise le code en classes.

```python
class Animal:
    def __init__(self, nom: str, espece: str):
        self.nom = nom
        self.espece = espece

    def parler(self) -> str:
        return f"{self.nom} ({self.espece}) dit : ..."

class Chien(Animal):
    def parler(self) -> str:
        return f"{self.nom} aboie : Woof !"

rex = Chien("Rex", "Labrador")
print(rex.parler())  # Rex aboie : Woof !
```

## Structures de données essentielles

| Structure | Syntaxe | Mutable | Ordonné |
|---|---|---|---|
| Liste | `[1, 2, 3]` | Oui | Oui |
| Tuple | `(1, 2, 3)` | Non | Oui |
| Dict | `{"a": 1}` | Oui | Oui (Python 3.7+) |
| Set | `{1, 2, 3}` | Oui | Non |

## Gestion des exceptions

```python
try:
    resultat = 10 / 0
except ZeroDivisionError as e:
    print(f"Erreur : {e}")
except (TypeError, ValueError):
    print("Type ou valeur invalide")
finally:
    print("Exécuté dans tous les cas")
```

## Conseils pour progresser

- Pratiquer chaque jour, même 20 minutes
- Utiliser des projets concrets (bot Discord, script d'automatisation)
- Lire le code d'autres développeurs sur GitHub
- Maîtriser les list comprehensions et les générateurs
