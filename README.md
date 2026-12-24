# Détection d’anomalies — Smart City

Ce dépôt rassemble des interfaces et des scripts autour de la détection, du signalement et de la visualisation d’anomalies urbaines.

## Aperçu

- Une interface webcam propose des modes de classification pour l’état des routes et les déchets.
- Un tableau de bord présente des anomalies détectées.
- Un script Python récupère des données Firebase et utilise Folium pour les représenter sur une carte.

## Technologies

HTML, CSS et JavaScript ; TensorFlow.js et Teachable Machine ; Firebase ; Python, Folium, pandas et Chart.js.

## Organisation

- `project/project/` : interface Smart City Monitor et modèles.
- `hackathon/hackathon/` : tableau de bord et fichier CSV d’anomalies.
- `ls_emsi/ls_emsi/` : scripts Python, ressources et données associées.

## Environnement

Les interfaces chargent des bibliothèques externes et certaines fonctionnalités dépendent de Firebase. La webcam nécessite un navigateur compatible et l’autorisation d’accès à la caméra.

Les scripts Python nécessitent leurs dépendances et une configuration adaptée.
