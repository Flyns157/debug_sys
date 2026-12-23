"""Point d'entrée simplifié : un seul fichier de log, réglé par une configuration."""
from datetime import datetime
import os
import re
from string import Formatter

from .logger import Logger

# Donnent ensemble la même présentation que Logger.
DEFAULT_FORMAT = '({number}) : {date} : {type} : {message}'
DEFAULT_DATE_FORMAT = '%Y-%m-%d %H:%M:%S.%f'


class Types:
    """Types de message usuels, écrits dans le champ {type} d'une entrée."""
    INFO = "INFO"
    DEBUG = "DEBUG"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Levels:
    """Niveaux de gravité, du moins au plus grave. NOTSET, comme niveau minimal, laisse tout passer."""
    NOTSET = 0
    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40
    CRITICAL = 50


class Config:
    """Réglages d'un DebugSys."""

    def __init__(self, log_dir: str, log_file: str, log_level: int = Levels.NOTSET,
                 log_format: str = DEFAULT_FORMAT, log_date_format: str = DEFAULT_DATE_FORMAT):
        """
        Regroupe les réglages, sans créer de fichier.

        Paramètres :
            log_dir (str): Le dossier du fichier journal, créé s'il n'existe pas.
            log_file (str): Le nom du fichier journal. L'extension '.log' est ajoutée si elle manque.
            log_level (int, facultatif): Le niveau minimal enregistré. Par défaut, tous le sont.
            log_format (str, facultatif): Le modèle str.format d'une entrée. Ses champs sont :
                                          {number}, le numéro de l'entrée (int) ;
                                          {date}, la date mise en forme par log_date_format ;
                                          {type}, le type du message ;
                                          {message}, le contenu du message.
                                          Par défaut, le format de Logger.
            log_date_format (str, facultatif): Le format de la date, en syntaxe strftime.
        """
        self.log_dir = log_dir
        self.log_file = log_file
        self.log_level = log_level
        self.log_format = log_format
        self.log_date_format = log_date_format


class FormattedLogger(Logger):
    """Logger dont les entrées suivent un modèle. Son fichier ne contient pas de ligne d'initialisation."""

    def __init__(self, file: str, log_format: str = DEFAULT_FORMAT, date_format: str = DEFAULT_DATE_FORMAT):
        """
        Ouvre ou crée le fichier journal (voir Logger et Config pour les arguments).

        Lève :
            ValueError: Si un format est invalide. Aucun fichier n'est alors créé.
        """
        self._log_format = log_format
        self._date_format = date_format
        self.num_log = 0
        try:
            self._format_entry('', '')
        except (LookupError, ValueError, AttributeError, TypeError) as e:
            raise ValueError(
                f"Format de log invalide : {log_format!r}, avec la date {date_format!r} ({e}). "
                "Champs possibles : {number}, {date}, {type}, {message}."
            ) from e
        self._number_pattern = self._build_number_pattern(log_format)
        super().__init__(file)

    @classmethod
    def _build_number_pattern(cls, log_format: str) -> re.Pattern | None:
        """Renvoie l'expression qui retrouve le numéro dans une entrée, ou None si le modèle n'en contient pas."""
        pattern, found = '', False
        for literal, field, _, _ in Formatter().parse(log_format):
            pattern += re.escape(cls._escape_line_breaks(literal))
            if field == 'number' and not found:
                pattern += ' *([0-9]{1,18}) *'  # Complété ou non par des zéros ou des espaces.
                found = True
            elif field is not None:
                pattern += '.*?'
        return re.compile(pattern) if found else None

    def _first_line(self) -> str:
        """Laisse le fichier vide à sa création, pour qu'il ne contienne que des entrées au format demandé."""
        return ''

    def _number_of(self, line: str) -> int:
        """Lit le numéro selon le modèle ou, à défaut, selon le format de Logger."""
        entry = self._number_pattern and self._number_pattern.fullmatch(line.rstrip('\n'))
        return int(entry[1]) if entry else super()._number_of(line)

    def _format_entry(self, msg_type: str, message: str) -> str:
        """Applique le modèle. Les sauts de ligne venant des formats sont échappés, comme ceux des messages."""
        return self._escape_line_breaks(self._log_format.format(
            number=self.num_log,
            date=datetime.now().strftime(self._date_format),
            type=msg_type,
            message=message,
        ))


class DebugSys:
    """
    Enregistre des messages dans un seul fichier, selon une configuration.

    Attributs :
        config (Config): La configuration. Seul un changement de log_level est pris en compte après la création.
        logger (Logger): Le logger du fichier, pour print_logs() et clear_logs(). Son log() ne filtre pas les niveaux.
    """

    def __init__(self, config: Config):
        """
        Ouvre ou crée le fichier log_dir/log_file.

        Lève :
            ValueError: Si log_format ou log_date_format est invalide.
        """
        self.config = config
        self.logger = FormattedLogger(
            os.path.join(config.log_dir, config.log_file), config.log_format, config.log_date_format
        )

    def log(self, message: object, level: int = Levels.INFO, type: object | list[object] = Types.INFO) -> None:
        """
        Enregistre un message, sauf si son niveau est inférieur à config.log_level.

        Paramètres :
            message (object): Le contenu du message, converti avec str() et coupé à 150 caractères.
            level (int, facultatif): Le niveau, qui sert seulement au filtrage. Par défaut, Levels.INFO.
            type (object | list[object], facultatif): Le ou les types écrits dans l'entrée. Par défaut, Types.INFO.
        """
        if level >= self.config.log_level:
            self.logger.log(type, message)

    def debug(self, message: object) -> None:
        """Enregistre un message de niveau DEBUG."""
        self.log(message, Levels.DEBUG, Types.DEBUG)

    def info(self, message: object) -> None:
        """Enregistre un message de niveau INFO."""
        self.log(message, Levels.INFO, Types.INFO)

    def warning(self, message: object) -> None:
        """Enregistre un message de niveau WARNING."""
        self.log(message, Levels.WARNING, Types.WARNING)

    def error(self, message: object) -> None:
        """Enregistre un message de niveau ERROR."""
        self.log(message, Levels.ERROR, Types.ERROR)

    def critical(self, message: object) -> None:
        """Enregistre un message de niveau CRITICAL."""
        self.log(message, Levels.CRITICAL, Types.CRITICAL)
