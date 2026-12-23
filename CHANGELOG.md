# Changelog

Ce fichier suit le format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet applique le [versionnage sémantique](https://semver.org/lang/fr/).

Chaque PR qui change le comportement ajoute une ligne sous « Non publié », dans la rubrique qui convient, avec le numéro de son ticket. À la sortie d'une version, ces lignes passent sous son numéro et sa date.

Les changements des versions 3.4.6 et antérieures n'ont pas été consignés ici : voir l'historique Git.

## Non publié

### Ajouté

### Modifié

- **Incompatible :** les loggers passés à `LogManager(...)` sans mot-clé sont nommés d'après leur fichier seul, sans dossier ni extension `.log`. `l/a.log` donne `A` au lieu de `L/A`, et `app.2026.log` donne `APP.2026` au lieu de `APP`. (#15)
- **Changement incompatible :** `LogManager.clear_logs()` lève une `ValueError` pour un logger inconnu, comme `log()` et `print_logs()`, au lieu d'afficher un message et de renvoyer `False` (#18).

### Supprimé

### Corrigé

- `LogManager(...)` et `add_logger()` émettent un avertissement quand le nom d'un logger est déjà celui d'un attribut de `LogManager`, comme `log` : le logger n'est alors accessible que par `manager['log']`. (#16)
- `LogManager(...)` lève une `ValueError` quand deux loggers ont le même nom, au lieu de remplacer le premier par le second. (#15)
- Les exceptions, les nombres, `None` et tout autre objet passé comme message, ou dans une liste de types, sont enregistrés sous leur forme `str()` au lieu de produire une ligne `LOG_ERROR`. (#8)
- `clear_logs()` n'échoue plus sur les messages accentués quand l'encodage du système n'est pas UTF-8 : les fichiers de log et leurs archives sont toujours lus et écrits en UTF-8. (#4)
