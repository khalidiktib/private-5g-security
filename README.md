# Sécurité des réseaux privés 5G

Projet académique INPT — Groupe 5 | Laboratoire réalisé le 24 décembre 2026.

Étude des risques de confidentialité et d'accès non autorisé dans un réseau privé 5G simulé, avec proposition d'une authentification complémentaire. Les expérimentations portent exclusivement sur des équipements et des données fictifs dans un laboratoire local autorisé.

## Résultats principaux

| Expérience | Résultat observé |
|---|---|
| Déploiement | 13 services du cœur + 2 conteneurs UERANSIM actifs |
| UE légitime | Enregistrement et session PDU réussis, IP 192.168.100.2 |
| Connectivité UE–UPF | 5/5 réponses, 0 % de perte, RTT moyen 2,442 ms |
| UE inconnu | FIVEG_SERVICES_NOT_ALLOWED ; aucune interface TUN |
| Confidentialité N3 | 20 paquets GTP-U capturés, ICMP interne lisible |
| Prototype Ed25519 | 7/7 tests, 5/5 scénarios, médiane locale 0,123 ms (200 mesures) |

![Analyse Wireshark du trafic GTP-U](results/5g/wireshark_gtpu.png)

## Architecture

```mermaid
flowchart LR
  UE[UE UERANSIM] <-->|Radio simulée| GNB[gNodeB UERANSIM]
  GNB <-->|N2 NGAP / SCTP| AMF[AMF]
  GNB <-->|N3 GTP-U| UPF[UPF]
  AMF --> AUSF[AUSF]
  AUSF --> UDM[UDM / UDR]
  UDM --> DB[(MongoDB)]
  AMF --> SMF[SMF]
  SMF <-->|N4 PFCP| UPF
  UPF --> DN[Réseau de données local]
  UPF -. Capture autorisée .-> WS[Wireshark]
  AUTH[Prototype Ed25519 indépendant] --> REG[Registre local chaîné]
```

Le prototype applicatif n'est pas intégré au cœur 5G. Le contrat Solidity est une proposition, non déployée.

## Organisation du dépôt

```text
private-5g-security/
├── auth/                # Modèle Ed25519, démonstration, contrat Solidity
├── lab/                 # Scripts d'installation et de simulation
├── tests/               # Tests unitaires Python
├── results/             # Preuves expérimentales, CSV et graphique
│   └── 5g/              # Logs, interfaces, ping, PCAP et Wireshark
├── report/              # Rapport PDF et Word
│   └── latex/           # Source INPT, bibliographie et figures
├── requirements.txt
├── setup.sh
├── .gitignore
└── README.md
```

`lab/upstream/` et `.venv/` sont générés localement et exclus de Git.

## 1. Prérequis

Environnement validé : Windows 11, Ubuntu 24.04 sous WSL2, Python 3.12.3, Docker 29.8.2, Compose 5.6.0, Wireshark 4.6.3, 16 Go de RAM physique (7,6 Gio alloués à Docker). Le noyau doit permettre SCTP et TUN. Le support WSL n'est pas garanti sur d'autres machines.

Démarrer Docker Desktop et activer son intégration Ubuntu. Travailler dans le système de fichiers Linux, pas dans `/mnt/c`. Depuis la racine du dépôt :

```bash
sudo apt update
sudo apt install -y python3-venv git
bash lab/check.sh
```

## 2. Prototype d'authentification

Les scripts de démonstration écrivent dans `results/`. Pour conserver les preuves originales, faire les essais dans une copie du dépôt ou sauvegarder ce dossier avant toute nouvelle exécution.

```bash
bash setup.sh
source .venv/bin/activate
python -m unittest discover -s tests -v
```

`auth/model.py` met en œuvre un challenge à usage unique, une signature Ed25519, une expiration et la révocation. `auth/demo.py` mesure 200 authentifications locales et génère le CSV et l'histogramme.

![Distribution des latences locales](results/latency.png)

La latence locale n'est pas un RTT 5G. Le fichier `results/demo.txt` conserve une ancienne mesure (0,162 ms) ; le CSV de la machine cible fait foi (0,123 ms).

## 3. Préparer le laboratoire

```bash
bash lab/prepare.sh
```

Ce script récupère [docker_open5gs](https://github.com/herlesupreeth/docker_open5gs), puis les images Open5GS et UERANSIM. La révision observée est `da68435950ae1a761e5d812aace5b6281b855da2` ; les digests figurent dans `results/images.txt`. Les tags `master` sont mobiles : une installation ultérieure peut différer. Inspecter les fichiers Compose et `.env` avant démarrage, vérifier les sous-réseaux et limiter le port WebUI à `127.0.0.1:9999` dans `lab/upstream/sa-deploy.yaml`. Ne pas exposer les interfaces de gestion au LAN. Les composants peuvent demander des privilèges réseau élevés : uniquement sur un laboratoire de confiance.

## 4. Démarrer le cœur 5G

```bash
bash lab/start.sh
docker ps
docker logs amf --tail 30
docker logs upf --tail 30
```

Le script sélectionne les 13 services nécessaires, sans Grafana ni `metrics` (image secondaire absente lors de notre premier essai). Vérifier l'association PFCP entre SMF et UPF et l'enregistrement des fonctions auprès du NRF.

## 5. Enregistrer l'abonné fictif

Ouvrir `http://localhost:9999` ; consulter les instructions Open5GS pour le compte initial, puis changer immédiatement son mot de passe. Relever les paramètres du template UE et du fichier `.env` local. Créer un abonné correspondant exactement à `UE1_IMSI`, `UE1_KI`, `UE1_OP`, `UE1_AMF`. Dans la configuration testée, le type est OP (pas OPc), DNN `internet`, SST 1, SD vide, IPv4, 5QI 9. Les clés du laboratoire ne doivent jamais être utilisées en production.

![Abonné fictif enregistré](report/latex/figures/abonne_valide.png)

## 6. Démarrer et vérifier UERANSIM

```bash
bash lab/ran.sh
docker logs nr_gnb --tail 40
docker logs nr_ue --tail 60
docker exec nr_ue ip addr
docker exec upf ip addr
```

Rechercher NG Setup successful, Registration accept, PDU Session Establishment Accept et `uesimtun0`. Ne pas utiliser `--remove-orphans` : les fichiers Compose partagent le même projet.

## 7. Expérience de connectivité

```bash
docker exec nr_ue ping -I uesimtun0 -c 5 192.168.100.1
```

Vérifier d'abord que cette adresse est bien celle de `ogstun` dans l'UPF. L'interface TUN force le passage par la session simulée. La preuve originale est dans [ping_baseline.txt](results/5g/ping_baseline.txt). Les mesures ne représentent pas les performances d'une radio 5G réelle.

## 8. Contrôle négatif d'accès

`lab/test_unauthorized.sh` reproduit le test d'un second abonné fictif non provisionné, sans chercher à contourner l'authentification. Vérifier que l'adresse Docker prévue par le script est libre, que l'IMSI fictif n'est pas enregistré et que la configuration correspond à la topologie locale. Exécuter uniquement dans ce laboratoire. Supprimer uniquement l'ancien conteneur de test arrêté si nécessaire avant de relancer le script. Le script écrit les preuves dans `results/5g/`.

```bash
bash lab/test_unauthorized.sh
docker stop nr_ue_unauthorized
docker exec nr_ue ping -I uesimtun0 -c 3 192.168.100.1
```

Résultat constaté : [journal UE refusé](results/5g/ue_unauthorized.log) et [interfaces](results/5g/unauthorized_interfaces.txt). La connexion RRC seule ne signifie pas que l'accès 5G a été autorisé.

## 9. Observation de la confidentialité N3

Dans deux terminaux Ubuntu, capturer uniquement les paquets de test du laboratoire :

```bash
# Terminal 1
 docker exec -it upf tcpdump -i eth0 -nn -s 0 -w /tmp/gtpu_capture.pcap udp port 2152
# Terminal 2
 docker exec nr_ue ping -I uesimtun0 -c 10 192.168.100.1
```

Arrêter la capture avec Ctrl+C puis copier le fichier dans un nouveau chemin pour ne pas remplacer la preuve originale :

```bash
docker cp upf:/tmp/gtpu_capture.pcap results/5g/gtpu_new.pcap
```

Ouvrir le PCAP dans Wireshark, filtrer `gtp`, développer GTP puis IP interne et ICMP. La [capture originale](results/5g/gtpu_capture.pcap) contient 20 paquets de test. L'encapsulation GTP-U ne fournit pas de chiffrement intrinsèque ; la lisibilité de l'ICMP au point de capture illustre le risque sur N3. Elle ne démontre pas la possibilité de déchiffrer HTTPS ni une vulnérabilité de tous les réseaux 5G.

## 10. Arrêt du laboratoire

```bash
docker stop nr_ue_unauthorized  # si le conteneur de test est actif
bash lab/stop.sh
```

Le script ne supprime pas les volumes. Ne pas utiliser de nettoyage global Docker.

## 11. Rapport et preuves

- [Rapport PDF](report/rapport_5g.pdf) et [Word](report/rapport_5g.docx) : version consolidée, page de garde à compléter.
- [Source LaTeX](report/latex/main.tex) : importer dans la template INPT existante avec `bibtex.bib` et `figures/`. La classe originale et ses logos ne sont pas fournis. Le mode condensé est activé ; vérifier le maximum de 14 pages.
- [Synthèse des expériences](results/5g_observations.csv), [scénarios d'authentification](results/auth_cases.csv), [mesures](results/latency_ms.csv), [tests](results/unit_tests.txt).

## 12. Limites et recommandations

- UERANSIM simule les protocoles, pas la couche radio physique.
- Le chiffrement NAS nul observé est propre à la configuration du laboratoire ; il ne signifie pas que tout le trafic 5G est non chiffré.
- Recommander IPsec pour le transport selon le modèle de menace, segmentation, TLS applicatif et durcissement des interfaces d'administration.
- Le registre local chaîné n'est pas une blockchain distribuée. Le smart contract n'a pas été compilé ni déployé. Aucune comparaison HTTP/HTTPS n'a été réalisée.
- Les résultats sont des observations d'un laboratoire et non une certification de sécurité.

## Équipe — Groupe 5

Kaoutar BOUTJANOUITE, Wissal EL ABDOUSSI, Khalid IKTIB, Iliace NASSOUH, Nouhaila SALAHMI, Mustapha SELLAM.

## Références

[Open5GS](https://open5gs.org/), [UERANSIM](https://github.com/aligungr/UERANSIM), [docker_open5gs](https://github.com/herlesupreeth/docker_open5gs), [3GPP](https://www.3gpp.org/), [RFC 8032 — EdDSA](https://www.rfc-editor.org/rfc/rfc8032). Bibliographie détaillée dans `report/latex/bibtex.bib`.

Avant publication publique, obtenir l'accord des membres, retirer les identifiants et clés de laboratoire visibles dans les captures si nécessaire, et contrôler les journaux et le PCAP. Aucune donnée d'un réseau tiers ne doit être publiée.
