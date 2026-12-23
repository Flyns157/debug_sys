# Changelog

Ce fichier suit le format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet applique le [versionnage sémantique](https://semver.org/lang/fr/).

Chaque PR qui change le comportement ajoute une ligne sous « Non publié », dans la rubrique qui convient, avec le numéro de son ticket. À la sortie d'une version, ces lignes passent sous son numéro et sa date.

Les changements des versions 3.4.6 et antérieures n'ont pas été consignés ici : voir l'historique Git.

## Non publié

## 4.0.0 - 2026-12-23

### Ajouté

- `DebugSys.critical()` enregistre un message de niveau `CRITICAL`. (#14)
- `DebugSys`, `Config`, `Levels` et `Types` sont exportés dans `__all__`. Seuls `log_dir` et `log_file` sont obligatoires dans `Config` : par défaut, tous les niveaux sont enregistrés, au même format que `Logger`. (#14)
- Le paquet s'installe et fonctionne aussi sous Python 3.10 et 3.11, au lieu d'exiger Python 3.12. (#20)

### Modifié

- **Incompatible :** les loggers passés à `LogManager(...)` sans mot-clé sont nommés d'après leur fichier seul, sans dossier ni extension `.log`. `l/a.log` donne `A` au lieu de `L/A`, et `app.2026.log` donne `APP.2026` au lieu de `APP`. (#15)
- **Changement incompatible :** `LogManager.clear_logs()` lève une `ValueError` pour un logger inconnu, comme `log()` et `print_logs()`, au lieu d'afficher un message et de renvoyer `False` (#18).
- **Changement incompatible :** `add_logger()` lève une `ValueError` quand un logger porte déjà ce nom, au lieu de le remplacer sans avertir. Pour le remplacer volontairement, retirez-le d'abord : `del manager.loggers['api']`. (#45)
- Les messages d'erreur de `LogManager` encore en anglais (argument qui n'est pas un `Logger`, attribut ou logger inconnu) sont en français. Les types d'exception ne changent pas. (#22)
- La ligne écrite à la création d'un fichier de log devient `INITIALISATION DU LOGGER ET CRÉATION DU FICHIER LOG`, au lieu de `INITIALIZE LOGGER AND CREATE FILE LOG`. (#22)

### Corrigé

- L'installation depuis l'archive source n'échoue plus : l'archive contient `requirements.txt`, lu par `setup.py` (#3).
- `LogManager(...)` et `add_logger()` émettent un avertissement quand le nom d'un logger est déjà celui d'un attribut de `LogManager`, comme `log` : le logger n'est alors accessible que par `manager['log']`. (#16)
- `copy.copy()`, `copy.deepcopy()` et `pickle` fonctionnent sur un `LogManager` au lieu de lever `RecursionError`. (#17)
- `print_logs(0)` n'affiche plus tout le fichier, et un nombre de lignes négatif lève `ValueError` (#19).
- `LogManager(...)` lève une `ValueError` quand deux loggers ont le même nom, au lieu de remplacer le premier par le second. (#15)
- Les exceptions, les nombres, `None` et tout autre objet passé comme message, ou dans une liste de types, sont enregistrés sous leur forme `str()` au lieu de produire une ligne `LOG_ERROR`. (#8)
- `clear_logs()` n'échoue plus sur les messages accentués quand l'encodage du système n'est pas UTF-8 : les fichiers de log et leurs archives sont toujours lus et écrits en UTF-8. (#4)
- Un message ou un type contenant un saut de ligne ne peut plus imiter une fausse entrée : les sauts de ligne sont échappés de façon visible (`\n`, `\r`…) et chaque entrée occupe une seule ligne. (#9)
- `Logger('foo')` ne crée plus de fichier `foo` inutile : la ligne d'initialisation est écrite dans `foo.log`, comme les messages. (#11)
- `clear_logs()` n'écrase plus une archive existante : un suffixe `_1`, `_2`, etc. est ajouté si le nom est déjà pris. Le nom est une date valide quel que soit le numéro de la première entrée, et un log vide ne crée plus d'archive. (#5)
- `clear_logs()` émet un `UserWarning` indiquant le dossier demandé et celui utilisé quand `saving_folder` n'existe pas, au lieu de ranger l'archive à côté du log sans le signaler. (#7)
- `clear_logs()` renvoie `False` au lieu de `None` quand le fichier de log n'existe pas. (#6)
- Un message plus long que `content_size_limit` se termine par « … », compris dans la limite, au lieu d'être coupé sans aucun signe. (#10)
- `Logger('logs/app.log')` crée les dossiers parents manquants au lieu de lever `FileNotFoundError`. (#12)
- La numérotation des entrées reprend après le plus grand numéro déjà présent à l'ouverture d'un fichier existant, au lieu de repartir à 1. Les numéros restent uniques et dans l'ordre quand plusieurs threads partagent un `Logger`, et `clear_logs()` n'efface plus un message écrit par un autre thread pendant l'archivage. (#13)
- `DebugSys(config)` ne lève plus `TypeError` et applique sa configuration : fichier `log_dir/log_file`, niveau minimal `log_level`, modèle `log_format` et format de date `log_date_format`. L'attribut `log_manager`, qui n'avait jamais pu être créé, est remplacé par `logger`. (#14)
