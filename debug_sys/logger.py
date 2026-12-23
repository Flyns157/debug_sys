from datetime import datetime
from itertools import count
import os
import re
import sys
import warnings

# Début d'une entrée : « (numéro) : AAAA-MM-JJ HH:MM:SS », le numéro étant « - » à la création du fichier.
ENTRY_DATE = re.compile(r'\((?:[0-9]+|-)\) : ([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2})')

class Logger:
    """
    Classe pour enregistrer des messages dans un fichier journal.
    """
    def __init__(self, file: str = 'gaza.log'):
        """
        Initialise un objet Logger.

        Args:
            file (str, optional): Le nom du fichier journal. Par défaut, 'gaza.log'.

        Retourne:
            None
        """
        self.file = file if file.endswith('.log') else file + '.log'
        self.num_log = 0
        # create the file log
        if not os.path.exists(file):
            with open(file, 'w', encoding="UTF8") as file:file.write(f'(-) : {datetime.now()} : INITIALIZE LOGGER AND CREATE FILE LOG\n')

    def log(self, msg_type: object | list[object], msg_content: object, content_size_limit: int = 150) -> None:
        """
        Enregistre un message dans un fichier journal spécifié.

        Cette fonction ajoute une nouvelle entrée dans le fichier journal spécifié,
        avec un numéro d'entrée, la date et l'heure actuelles, le type de message et
        le contenu du message. Si le contenu du message dépasse la limite de taille
        spécifiée, seuls les premiers caractères jusqu'à la limite sont enregistrés.

        Args:
            msg_type (object | list[object]): Le ou les types du message à enregistrer, convertis avec str().
            msg_content (object): Le contenu du message à enregistrer (texte, exception, nombre, None...),
                                  converti avec str().
            content_size_limit (int, optional): La limite de taille du contenu du message.
                                                Par défaut, elle est fixée à 150 caractères.

        Retourne:
            None
        """
        self.num_log += 1
        try:
            if isinstance(msg_type, (list, tuple)): msg_type = ' | '.join(map(str, msg_type))
            with open(self.file, 'a', encoding="UTF8") as file:
                file.write(f'({self.num_log}) : {datetime.now()} : {msg_type} : {str(msg_content)[:content_size_limit]}\n')
        except Exception as e:
            with open(self.file, 'a', encoding="UTF8") as file:
                file.write(f'({self.num_log}) : {datetime.now()} : LOG_ERROR : {e}\n')

    def clear_logs(self, archive: bool = True, saving_folder: str = None) -> bool:
        """
        Efface le contenu d'un fichier log et l'archive éventuellement dans un dossier spécifié.

        L'archive porte la date de la première entrée (AAAA-MM-JJ_HHMMSS.log), suivie de _1, _2, etc. si
        ce nom est déjà pris : une archive existante n'est jamais écrasée. Un log vide n'est pas archivé.
        Si l'archivage échoue, le fichier log est conservé tel quel.

        Paramètres :
        - archive (bool, facultatif) : Si True, le fichier log sera archivé avant d'être effacé.
            Par défaut, True.
        - saving_folder (str, facultatif) : Chemin d'accès du dossier dans lequel l'archive du fichier log
            sera sauvegardée. Si aucun dossier n'est spécifié ou si le dossier n'existe pas, l'archive sera
            sauvegardée dans le même dossier que le fichier log d'origine.
            Par défaut, None.

        Avertit :
        - UserWarning : Si une archive doit être créée et que saving_folder n'est pas un dossier existant.

        Retourne :
        - bool : True si le fichier log a été effacé et éventuellement archivé avec succès, False sinon.

        """

        try:
            if os.path.isfile(self.file):
                with open(self.file, 'r+', encoding="UTF8") as log_file:
                    logs = log_file.read()
                    if archive and logs:
                        self._write_archive(self._archive_folder(saving_folder), logs)
                    log_file.seek(0)
                    log_file.write('')
                    log_file.truncate()
                return True
        except Exception as e:
            print(f"Une erreur s'est produite : {e}")
            return False
    
    def _archive_folder(self, saving_folder: str | None) -> str:
        """Renvoie le dossier demandé ou, à défaut, celui du log, en avertissant si le dossier demandé n'existe pas."""
        if saving_folder is not None and os.path.isdir(saving_folder):
            return saving_folder
        log_folder = os.path.dirname(self.file)
        if saving_folder is not None:
            # Désigne la ligne de l'appelant, que l'appel passe par LogManager ou non.
            stacklevel, frame = 1, sys._getframe()
            while frame and frame.f_globals.get('__package__') == __package__:
                stacklevel, frame = stacklevel + 1, frame.f_back
            warnings.warn(
                f"Le dossier d'archive '{saving_folder}' n'existe pas : "
                f"l'archive est placée dans '{os.path.abspath(log_folder)}'.",
                stacklevel=stacklevel,
            )
        return log_folder

    @staticmethod
    def _archive_name(logs: str) -> str:
        """Renvoie le nom d'archive, sans extension, tiré de la première entrée ou, à défaut, de l'heure actuelle."""
        date = datetime.now()
        entry = ENTRY_DATE.match(logs)
        if entry:
            try:
                date = datetime.fromisoformat(entry[1])
            except ValueError:
                pass  # Date impossible, par exemple un 31 février : garder l'heure actuelle.
        return date.strftime('%Y-%m-%d_%H%M%S')

    @classmethod
    def _write_archive(cls, folder: str, logs: str) -> None:
        """Écrit les logs dans une nouvelle archive du dossier, sans jamais remplacer un fichier existant."""
        name = cls._archive_name(logs)
        for number in count():
            path = os.path.join(folder, f"{name}_{number}.log" if number else f"{name}.log")
            try:
                # Le mode 'x' échoue si le fichier existe, même s'il vient d'être créé par un autre processus.
                archived_logs = open(path, 'x', encoding="UTF8")
            except FileExistsError:
                continue
            try:
                with archived_logs:
                    archived_logs.write(logs)
            except BaseException:
                os.remove(path)  # Ne pas laisser une archive incomplète.
                raise
            return

    def print_logs(self, num_lines: int = 10) -> None:
        """
        Affiche les dernières entrées du fichier journal.

        Cette fonction affiche les dernières entrées du fichier journal spécifié,
        avec un numéro d'entrée, la date et l'heure actuelles, le type de message et
        le contenu du message.

        Args:
            num_lines (int, optional): Le nombre de lignes à afficher. Par défaut, 10.

        Retourne:
            None
        """
        try:
            with open(self.file, 'r', encoding="UTF8") as file:
                lines = file.readlines()[-num_lines:]
                for line in lines:
                    print(line.strip())
        except Exception as e:
            print(f"Une erreur s'est produite : {e}")
