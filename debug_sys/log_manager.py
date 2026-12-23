"""Gestion de plusieurs loggers, désignés par leur nom."""
import os
import warnings

from .logger import Logger

class LogManager:
    """Regroupe des loggers et leur transmet les opérations d'après leur nom."""

    def __init__(self, *args, **kwargs) -> None:
        """
        Initialise un gestionnaire avec des loggers existants.

        Paramètres :
            *args (Logger): Loggers nommés d'après leur fichier, sans dossier ni extension '.log',
                            en majuscules : './l/a.log' donne 'A'.
            **kwargs (Logger): Loggers nommés par leur mot-clé, tel quel.

        Lève :
            TypeError: Si un argument n'est pas un Logger.
            ValueError: Si deux loggers ont le même nom.

        Avertit :
            UserWarning: Si un nom est déjà celui d'un attribut du gestionnaire (voir add_logger).
        """
        for logger in args + tuple(kwargs.values()):
            if not isinstance(logger, Logger):
                raise TypeError(f"Tous les arguments doivent être de type 'Logger', et non '{type(logger).__name__}'")
        self.loggers = dict(kwargs)
        for logger in args:
            name = os.path.basename(logger.file).removesuffix('.log').upper()
            if name in self.loggers:
                raise ValueError(
                    f"Deux loggers portent le nom '{name}' : '{self.loggers[name].file}' et '{logger.file}'. "
                    "Passez l'un d'eux par mot-clé pour lui donner un autre nom."
                )
            self.loggers[name] = logger
        for name in self.loggers:
            self._warn_if_masked(name)

    def _warn_if_masked(self, name: str) -> None:
        """Avertit si 'manager.<name>' désigne un attribut du gestionnaire et non le logger de ce nom."""
        # dir() plutôt que hasattr() : __getattr__ ferait passer les loggers pour des attributs.
        if name in dir(self):
            warnings.warn(
                f"Le logger '{name}' porte le nom d'un attribut de LogManager : 'manager.{name}' ne le désigne pas. "
                f"Utilisez manager['{name}'] ou choisissez un autre nom.",
                stacklevel=3,  # Désigne la ligne qui appelle le constructeur ou add_logger.
            )

    def __getattr__(self, name: str) -> Logger:
        """Donne accès à un logger par son nom, comme un attribut."""
        # copy et pickle lisent des attributs avant que loggers existe : passer par
        # self.loggers rappellerait __getattr__ sans fin.
        loggers = vars(self).get("loggers", {})
        if name in loggers:
            return loggers[name]
        raise AttributeError(f"L'objet 'LogManager' n'a pas d'attribut '{name}'")

    def __getitem__(self, name: str) -> Logger:
        """Donne accès à un logger par son nom, entre crochets."""
        if name in self.loggers:
            return self.loggers[name]
        raise KeyError(f"L'objet 'LogManager' n'a pas de logger '{name}'")

    def add_logger(self, name: str, file: str = 'gaza.log') -> None:
        """
        Ajoute un nouveau logger dans le gestionnaire de logs.

        Pour remplacer volontairement un logger, retirez d'abord l'ancien : del manager.loggers['api'].

        Paramètres :
            name (str): Le nom du logger à ajouter.
            file (str, facultatif):   Le nom du fichier journal dans lequel enregistrer les messages.
                                      Par défaut, 'gaza.log'.

        Retourne :
            None

        Lève :
            ValueError: Si un logger porte déjà ce nom. Il reste en place et aucun fichier n'est créé.

        Avertit :
            UserWarning: Si le nom est déjà celui d'un attribut du gestionnaire, comme 'log'.
                         Le logger reste accessible par manager['log'], mais pas par manager.log.
        """
        if name in self.loggers:
            raise ValueError(
                f"Un logger porte déjà le nom '{name}' : '{self.loggers[name].file}'. "
                f"Choisissez un autre nom, ou retirez-le d'abord avec del manager.loggers[{name!r}]."
            )
        self._warn_if_masked(name)
        self.loggers[name] = Logger(file)

    def log(self, name: str, msg_type: object | list[object], msg_content: object, content_size_limit: int = 150) -> None:
        """
        Enregistre un message dans le fichier journal d'un logger spécifié.

        Paramètres :
            name (str): Le nom du logger dans lequel enregistrer le message.
            msg_type (object | list[object]): Le ou les types du message à enregistrer, convertis avec str().
            msg_content (object): Le contenu du message à enregistrer (texte, exception, nombre, None...),
                                  converti avec str().
            content_size_limit (int, facultatif): La limite de taille du contenu du message.
                                                  Par défaut, elle est fixée à 150 caractères.
                                                  Un message plus long est coupé et se termine par « … ».

        Retourne :
            None
        """
        if name in self.loggers:
            self.loggers[name].log(msg_type, msg_content, content_size_limit)
        else:
            raise ValueError(f"Le logger '{name}' n'existe pas.")

    def clear_logs(self, name: str, archive: bool = True, saving_folder: str = None) -> bool:
        """
        Efface le contenu d'un fichier log d'un logger spécifié et l'archive éventuellement dans un dossier spécifié.

        Paramètres :
            name (str): Le nom du logger dont le fichier log sera effacé.
            archive (bool, facultatif):   Si True, le fichier log sera archivé avant d'être effacé.
                                          Par défaut, True.
            saving_folder (str, facultatif): Chemin d'accès du dossier dans lequel l'archive du fichier log
                                              sera sauvegardée. Si aucun dossier n'est spécifié ou si le dossier n'existe pas,
                                              l'archive sera sauvegardée dans le même dossier que le fichier log d'origine.
                                              Par défaut, None.

        Retourne :
            bool: True si le fichier log a été effacé et éventuellement archivé avec succès, False sinon.

        Lève :
            ValueError: Si aucun logger ne porte ce nom.

        Avertit :
            UserWarning: Si une archive doit être créée et que saving_folder n'est pas un dossier existant.
        """
        if name in self.loggers:
            return self.loggers[name].clear_logs(archive, saving_folder)
        else:
            raise ValueError(f"Le logger '{name}' n'existe pas.")

    def print_logs(self, name: str, limit: int = 10) -> None:
        """
        Affiche les derniers messages enregistrés dans le fichier log d'un logger spécifié.

        Paramètres :
            name (str): Le nom du logger dont les messages seront affichés.
            limit (int, facultatif): Le nombre de messages à afficher. Par défaut, 10.
                                     Avec 0, rien n'est affiché.

        Retourne :
            None

        Lève :
            ValueError: Si le logger n'existe pas ou si limit est négatif.
        """
        if name in self.loggers:
            self.loggers[name].print_logs(limit)
        else:
            raise ValueError(f"Le logger '{name}' n'existe pas.")
