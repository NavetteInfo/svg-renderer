---
title: "Le Modèle TCP/IP — Comprendre les couches réseau"
theme: reseau
level: intermediaire
tags: [tcp, ip, réseau, OSI, protocoles, couches]
author: NavetteInfo
date: 2026-05-30
---

# Le Modèle TCP/IP — Comprendre les couches réseau

## Introduction

Le modèle **TCP/IP** est la base de toute communication sur Internet. Comprendre ses couches est indispensable pour administrer des réseaux, déboguer des connexions ou préparer des certifications (CompTIA Network+, CCNA).

> Le modèle TCP/IP simplifie le modèle OSI (7 couches) en 4 couches fonctionnelles.

## Les 4 couches du modèle TCP/IP

| Couche | Nom | Protocoles | Rôle |
|---|---|---|---|
| 4 | Application | HTTP, DNS, FTP, SMTP | Interface avec les applications |
| 3 | Transport | TCP, UDP | Fiabilité, segmentation |
| 2 | Internet | IP, ICMP, ARP | Adressage, routage |
| 1 | Accès réseau | Ethernet, Wi-Fi | Transmission physique |

## La couche Transport : TCP vs UDP

### TCP — Transmission Control Protocol

TCP garantit la **livraison ordonnée** des données via un mécanisme d'accusé de réception (ACK).

```
Client                    Serveur
  |  ------ SYN -------->  |   (je veux me connecter)
  |  <----- SYN-ACK -----  |   (ok, je suis prêt)
  |  ------ ACK -------->  |   (parfait, on commence)
         Three-Way Handshake
```

### UDP — User Datagram Protocol

UDP est **sans connexion** et sans garantie de livraison. Idéal pour la rapidité.

```python
import socket

# Envoi UDP simple
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.sendto(b"Hello", ("192.168.1.1", 9999))
```

## Adressage IP

### IPv4

```
Format: 4 octets séparés par des points
Exemple: 192.168.1.100 / 24

Réseau: 192.168.1.0
Broadcast: 192.168.1.255
Plage hôtes: 192.168.1.1 → 192.168.1.254
```

### Masques de sous-réseau courants

| Notation CIDR | Masque | Hôtes max |
|---|---|---|
| /24 | 255.255.255.0 | 254 |
| /16 | 255.255.0.0 | 65 534 |
| /30 | 255.255.255.252 | 2 |
| /8 | 255.0.0.0 | 16 777 214 |

## Outils de diagnostic réseau

```bash
# Test de connectivité (ICMP)
ping 8.8.8.8

# Route des paquets
traceroute 8.8.8.8   # Linux/Mac
tracert 8.8.8.8      # Windows

# Afficher la table de routage
ip route show

# Résolution DNS
nslookup navetteinfo.fr
dig navetteinfo.fr A
```

## Points clés à retenir

- TCP = fiable mais lent (HTTP, SSH, FTP)
- UDP = rapide mais non fiable (DNS, VoIP, jeux en ligne)
- Chaque couche encapsule les données de la couche supérieure
- L'adresse IP identifie la machine, le port identifie le service
