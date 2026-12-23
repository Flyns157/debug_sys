# Changelog

Ce fichier suit le format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet applique le [versionnage sémantique](https://semver.org/lang/fr/).

Chaque PR qui change le comportement ajoute une ligne sous « Non publié », dans la rubrique qui convient, avec le numéro de son ticket. À la sortie d'une version, ces lignes passent sous son numéro et sa date.

Les changements des versions 3.4.6 et antérieures n'ont pas été consignés ici : voir l'historique Git.

## Non publié

### Ajouté

### Modifié

- **Incompatible :** les loggers passés à `LogManager(...)` sans mot-clé sont nommés d'après leur fichier seul, sans dossier ni extension `.log`. `l/a.log` donne `A` au lieu de `L/A`, et `app.2026.log` donne `APP.2026` au lieu de `APP`. (#15)

### Supprimé

### Corrigé

- `LogManager(...)` lève une `ValueError` quand deux loggers ont le même nom, au lieu de remplacer le premier par le second. (#15)
