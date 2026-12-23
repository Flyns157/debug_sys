"""Enregistrement de messages dans un fichier journal."""
from datetime import datetime
from itertools import count
import os
import re
import sys
import threading
import warnings

# Début d'une entrée : « (numéro) : AAAA-MM-JJ HH:MM:SS », le numéro étant « - » à la création du fichier.
ENTRY_DATE = re.compile(r'\((?:[0-9]+|-)\) : ([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2})')

# Numéro d'une entrée. La borne écarte les nombres démesurés d'un fichier abîmé, que int() peut refuser.
ENTRY_NUMBER = re.compile(r'\(([0-9]{1,18})\) : [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}')

# Termine un message coupé. Un seul caractère : il tient dans toute limite d'au moins 1.
TRUNCATION_MARK = '…'

class Logger:
    """
    Classe pour enregistrer des messages dans un fichier journal.

    Un même Logger peut être partagé entre plusieurs threads : les numéros restent uniques et dans
    l'ordre du fichier. Deux Logger, ou deux processus, qui écrivent dans le même fichier ne sont pas
    coordonnés.
    """
    def __init__(self, file: str = 'gaza.log'):
        """
        Initialise un objet Logger.

        Si le fichier existe déjà, la numérotation reprend après le plus grand numéro présent.

        Paramètres :
            file (str, facultatif): Le nom du fichier journal, créé s'il n'existe pas,
                                    avec ses dossiers parents.
                                    L'extension '.log' est ajoutée si elle manque. Par défaut, 'gaza.log'.

        Retourne :
            None
        """
        self.file = file if file.endswith('.log') else file + '.log'
        # Réentrant : un log() déclenché pendant un autre dans le même thread (signal, __del__) ne bloque pas.
        self._lock = threading.RLock()
        self.num_log = self._last_number()
        # Crée le fichier log.
        if not os.path.exists(self.file):
            folder = os.path.dirname(self.file)
            if folder:  # Vide pour un nom de fichier sans dossier.
                os.makedirs(folder, exist_ok=True)
            with open(self.file, 'w', encoding="UTF8") as log_file:
                log_file.write(self._first_line())

    def __getstate__(self) -> dict:
        """Exclut le verrou, que copy et pickle ne savent pas copier."""
        state = self.__dict__.copy()
        del state['_lock']
        return state

    def __setstate__(self, state: dict) -> None:
        """Restaure une copie en lui donnant son propre verrou."""
        self.__dict__.update(state)
        self._lock = threading.RLock()

    def _last_number(self) -> int:
        """Renvoie le plus grand numéro d'entrée du fichier, ou 0 s'il est absent, illisible ou sans numéro."""
        try:
            # Des octets invalides ne doivent pas masquer les numéros des autres lignes.
            with open(self.file, 'r', encoding="UTF8", errors='replace') as file:
                return max(map(self._number_of, file), default=0)
        except OSError:
            return 0

    def _first_line(self) -> str:
        """Renvoie le texte écrit à la création du fichier."""
        return f'(-) : {datetime.now()} : INITIALISATION DU LOGGER ET CRÉATION DU FICHIER LOG\n'

    def _number_of(self, line: str) -> int:
        """Renvoie le numéro de l'entrée contenue dans une ligne, ou 0 si elle n'en a pas."""
        entry = ENTRY_NUMBER.match(line)
        return int(entry[1]) if entry else 0

    def _format_entry(self, msg_type: str, message: str) -> str:
        """Renvoie la ligne à écrire, sans saut de ligne final, avec le numéro courant et l'heure actuelle."""
        return f'({self.num_log}) : {datetime.now()} : {msg_type} : {message}'

    def log(self, msg_type: object | list[object], msg_content: object, content_size_limit: int = 150) -> None:
        """
        Enregistre un message dans un fichier journal spécifié.

        Cette fonction ajoute une nouvelle entrée dans le fichier journal spécifié,
        avec un numéro d'entrée, la date et l'heure actuelles, le type de message et
        le contenu du message. Si le contenu du message dépasse la limite de taille
        spécifiée, il est coupé et se termine par « … », compris dans la limite.

        Une entrée occupe toujours une seule ligne : les sauts de ligne du type et du
        contenu sont échappés (un retour à la ligne devient les deux caractères \\n).

        Paramètres :
            msg_type (object | list[object]): Le ou les types du message à enregistrer, convertis avec str().
            msg_content (object): Le contenu du message à enregistrer (texte, exception, nombre, None...),
                                  converti avec str().
            content_size_limit (int, facultatif): La limite de taille du contenu du message.
                                                  Par défaut, elle est fixée à 150 caractères.
                                                  Elle s'applique avant l'échappement des sauts de ligne.

        Retourne :
            None
        """
        # Les conversions en texte appellent du code de l'appelant : les faire avant de prendre le verrou.
        try:
            if isinstance(msg_type, (list, tuple)): msg_type = ' | '.join(map(str, msg_type))
            entry = (self._escape_line_breaks(str(msg_type)),
                     self._escape_line_breaks(self._truncate(str(msg_content), content_size_limit)))
        except Exception as e:
            entry = self._error_entry(e)
        with self._lock:
            self.num_log += 1
            try:
                self._write_entry(*entry)
            except Exception as e:
                self._write_entry(*self._error_entry(e))

    def _write_entry(self, msg_type: str, message: str) -> None:
        """Ajoute une entrée au fichier, mise en forme par _format_entry. Le verrou doit être pris."""
        with open(self.file, 'a', encoding="UTF8") as file:
            file.write(f'{self._format_entry(msg_type, message)}\n')

    @classmethod
    def _error_entry(cls, error: Exception) -> tuple[str, str]:
        """Renvoie le type et le contenu de l'entrée qui remplace un message impossible à enregistrer."""
        return 'LOG_ERROR', cls._escape_line_breaks(str(error))

    @staticmethod
    def _truncate(text: str, limit: int | None) -> str:
        """
        Coupe un texte plus long que la limite et le termine par TRUNCATION_MARK, compris dans la limite.

        Une limite nulle ou négative donne un texte vide, et None ne coupe rien.
        """
        if limit is None or len(text) <= limit:
            return text
        return text[:limit - len(TRUNCATION_MARK)] + TRUNCATION_MARK if limit > 0 else ''

    @staticmethod
    def _escape_line_breaks(text: str) -> str:
        """Remplace chaque saut de ligne reconnu par str.splitlines() par sa forme échappée visible."""
        return ''.join(repr(char)[1:-1] if char.splitlines() == [''] else char for char in text)

    def clear_logs(self, archive: bool = True, saving_folder: str = None) -> bool:
        """
        Efface le contenu d'un fichier log et l'archive éventuellement dans un dossier spécifié.

        L'archive porte la date de la première entrée (AAAA-MM-JJ_HHMMSS.log), suivie de _1, _2, etc. si
        ce nom est déjà pris : une archive existante n'est jamais écrasée. Un log vide n'est pas archivé.
        Si l'archivage échoue, le fichier log est conservé tel quel.

        Un message enregistré par un autre thread pendant l'opération est écrit après l'effacement, et la
        numérotation continue sans repartir à 1.

        Paramètres :
        - archive (bool, facultatif) : Si True, le fichier log sera archivé avant d'être effacé.
            Par défaut, True.
        - saving_folder (str, facultatif) : Chemin d'accès du dossier dans lequel l'archive du fichier log
            sera sauvegardée. Si aucun dossier n'est spécifié ou si le dossier n'existe pas, l'archive sera
            sauvegardée dans le même dossier que le fichier log d'origine.
            Par défaut, None.

        Avertit :
        - UserWarning : Si une archive doit être créée et que saving_folder n'est pas un dossier existant.
            L'avertissement est émis une fois le log archivé et effacé.

        Retourne :
        - bool : True si le fichier log a été effacé et éventuellement archivé avec succès, False sinon,
            par exemple si le fichier log n'existe pas.

        """

        log_folder = os.path.dirname(self.file)
        folder_missing = False
        try:
            if os.path.isfile(self.file):
                with self._lock, open(self.file, 'r+', encoding="UTF8") as log_file:
                    logs = log_file.read()
                    if archive and logs:
                        folder_missing = saving_folder is not None and not os.path.isdir(saving_folder)
                        self._write_archive(log_folder if saving_folder is None or folder_missing else saving_folder, logs)
                    log_file.seek(0)
                    log_file.write('')
                    log_file.truncate()
            else:
                return False
        except Exception as e:
            print(f"Une erreur s'est produite : {e}")
            return False
        # Un avertissement peut appeler du code de l'appelant, qui écrit peut-être dans ce log : attendre l'effacement.
        if folder_missing:
            self._warn_missing_folder(saving_folder, log_folder)
        return True
    
    @staticmethod
    def _warn_missing_folder(saving_folder: str, log_folder: str) -> None:
        """Avertit que l'archive a été placée dans le dossier du log, car le dossier demandé n'existe pas."""
        # Désigne la ligne de l'appelant, que l'appel passe par LogManager ou non.
        stacklevel, frame = 1, sys._getframe()
        while frame and frame.f_globals.get('__package__') == __package__:
            stacklevel, frame = stacklevel + 1, frame.f_back
        warnings.warn(
            f"Le dossier d'archive '{saving_folder}' n'existe pas : "
            f"l'archive a été placée dans '{os.path.abspath(log_folder)}'.",
            stacklevel=stacklevel,
        )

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

        Paramètres :
            num_lines (int, facultatif): Le nombre de lignes à afficher. Par défaut, 10.
                                         Avec 0, rien n'est affiché.

        Retourne :
            None

        Lève :
            ValueError: Si num_lines est négatif.
        """
        if num_lines < 0:
            raise ValueError(f"Le nombre de lignes doit être positif ou nul : {num_lines}")
        try:
            with open(self.file, 'r', encoding="UTF8") as file:
                lines = file.readlines()
                # Un découpage [-num_lines:] renverrait tout le fichier pour 0.
                for line in lines[max(len(lines) - num_lines, 0):]:
                    print(line.strip())
        except Exception as e:
            print(f"Une erreur s'est produite : {e}")
