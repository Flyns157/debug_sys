from datetime import datetime
import os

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

        Une entrée occupe toujours une seule ligne : les sauts de ligne du type et du
        contenu sont échappés (un retour à la ligne devient les deux caractères \\n).

        Args:
            msg_type (object | list[object]): Le ou les types du message à enregistrer, convertis avec str().
            msg_content (object): Le contenu du message à enregistrer (texte, exception, nombre, None...),
                                  converti avec str().
            content_size_limit (int, optional): La limite de taille du contenu du message.
                                                Par défaut, elle est fixée à 150 caractères.
                                                Elle s'applique avant l'échappement des sauts de ligne.

        Retourne:
            None
        """
        self.num_log += 1
        try:
            if isinstance(msg_type, (list, tuple)): msg_type = ' | '.join(map(str, msg_type))
            with open(self.file, 'a', encoding="UTF8") as file:
                entry = self._escape_line_breaks(f'{msg_type} : {str(msg_content)[:content_size_limit]}')
                file.write(f'({self.num_log}) : {datetime.now()} : {entry}\n')
        except Exception as e:
            with open(self.file, 'a', encoding="UTF8") as file:
                file.write(f'({self.num_log}) : {datetime.now()} : LOG_ERROR : {self._escape_line_breaks(str(e))}\n')

    @staticmethod
    def _escape_line_breaks(text: str) -> str:
        """Remplace chaque saut de ligne reconnu par str.splitlines() par sa forme échappée visible."""
        return ''.join(repr(char)[1:-1] if char.splitlines() == [''] else char for char in text)

    def clear_logs(self, archive: bool = True, saving_folder: str = None) -> bool:
        """
        Efface le contenu d'un fichier log et l'archive éventuellement dans un dossier spécifié.

        Paramètres :
        - archive (bool, facultatif) : Si True, le fichier log sera archivé avant d'être effacé.
            Par défaut, True.
        - saving_folder (str, facultatif) : Chemin d'accès du dossier dans lequel l'archive du fichier log
            sera sauvegardée. Si aucun dossier n'est spécifié ou si le dossier n'existe pas, l'archive sera
            sauvegardée dans le même dossier que le fichier log d'origine.
            Par défaut, None.

        Retourne :
        - bool : True si le fichier log a été effacé et éventuellement archivé avec succès, False sinon.

        """

        try:
            if os.path.isfile(self.file):
                with open(self.file, 'r+', encoding="UTF8") as log_file:
                    logs = log_file.read()
                    if archive:
                        archive_filename = f"{logs[6:16]}_{logs[17:25].replace(':', '')}.log"
                        archive_path = os.path.join(saving_folder if saving_folder is not None and os.path.isdir(saving_folder) else os.path.dirname(self.file), archive_filename)
                        with open(archive_path, 'w', encoding="UTF8") as archived_logs:
                            archived_logs.write(logs)
                    log_file.seek(0)
                    log_file.write('')
                    log_file.truncate()
                return True
        except Exception as e:
            print(f"Une erreur s'est produite : {e}")
            return False
    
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
