# Changelog

Ce fichier suit le format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet applique le [versionnage sémantique](https://semver.org/lang/fr/).

Chaque PR qui change le comportement ajoute une ligne sous « Non publié », dans la rubrique qui convient, avec le numéro de son ticket. À la sortie d'une version, ces lignes passent sous son numéro et sa date.

Les changements des versions 3.4.6 et antérieures n'ont pas été consignés ici : voir l'historique Git.

## Non publié

### Ajouté

### Modifié

### Supprimé

### Corrigé

- Les exceptions, les nombres, `None` et tout autre objet passé comme message, ou dans une liste de types, sont enregistrés sous leur forme `str()` au lieu de produire une ligne `LOG_ERROR` (#8).
