---
title: "Introduction à Nmap — Scan de ports & Reconnaissance"
theme: cyber
level: debutant
tags: [nmap, scan, pentest, ports, reconnaissance]
author: NavetteInfo
date: 2026-05-30
---

# Introduction à Nmap — Scan de ports & Reconnaissance

## Qu'est-ce que Nmap ?

Nmap (Network Mapper) est l'outil de référence pour la **découverte réseau** et l'**audit de sécurité**. Utilisé par les pentesters, administrateurs système et chercheurs en cybersécurité du monde entier.

> **Important** : N'utilisez Nmap que sur des réseaux dont vous êtes propriétaire ou pour lesquels vous avez une autorisation explicite. Le scan non autorisé est illégal.

## Installation

```bash
# Debian / Ubuntu
sudo apt install nmap

# Arch Linux
sudo pacman -S nmap

# macOS
brew install nmap
```

## Commandes de base

### Scan simple d'une IP

```bash
nmap 192.168.1.1
```

### Scan d'un réseau entier

```bash
nmap 192.168.1.0/24
```

### Détection de version des services

```bash
nmap -sV 192.168.1.1
```

## Types de scans courants

| Commande | Type | Description |
|---|---|---|
| `nmap -sS` | SYN Stealth | Scan furtif (demi-connexion) |
| `nmap -sT` | TCP Connect | Connexion complète (plus détectable) |
| `nmap -sU` | UDP | Scan des ports UDP |
| `nmap -sP` | Ping | Découverte d'hôtes actifs |
| `nmap -A` | Agressif | OS + version + scripts |

## Scripts NSE

Nmap embarque un moteur de scripts (NSE) pour des tests avancés :

```bash
# Détection de vulnérabilités CVE
nmap --script vuln 192.168.1.1

# Bruteforce SSH
nmap --script ssh-brute 192.168.1.1

# Détection SMB
nmap --script smb-vuln-ms17-010 192.168.1.1
```

## Bonnes pratiques

- Toujours documenter vos scans dans un rapport de pentest
- Limiter la fréquence pour éviter de saturer le réseau cible
- Combiner avec Wireshark pour analyser le trafic généré
- Exporter les résultats en XML pour traitement automatisé
