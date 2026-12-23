# Changelog

Ce fichier suit le format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet applique le [versionnage sémantique](https://semver.org/lang/fr/).

Chaque PR qui change le comportement ajoute une ligne sous « Non publié », dans la rubrique qui convient, avec le numéro de son ticket. À la sortie d'une version, ces lignes passent sous son numéro et sa date.

Les changements des versions 3.4.6 et antérieures n'ont pas été consignés ici : voir l'historique Git.

## Non publié

### Ajouté

### Modifié

- **Changement incompatible :** `LogManager.clear_logs()` lève une `ValueError` pour un logger inconnu, comme `log()` et `print_logs()`, au lieu d'afficher un message et de renvoyer `False` (#18).

### Supprimé

### Corrigé

- `clear_logs()` n'échoue plus sur les messages accentués quand l'encodage du système n'est pas UTF-8 : les fichiers de log et leurs archives sont toujours lus et écrits en UTF-8. (#4)
- `clear_logs()` n'écrase plus une archive existante : un suffixe `_1`, `_2`, etc. est ajouté si le nom est déjà pris. Le nom est une date valide quel que soit le numéro de la première entrée, et un log vide ne crée plus d'archive. (#5)
