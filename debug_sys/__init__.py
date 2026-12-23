"""Module simplifié de gestion de logs."""
#=============================== ZONE DES IMPORTS ===============================

#=============================== ZONE D'INITIALISATION ===============================
__version__ = "4.0.0"
__authors__ = ["CUISSET Mattéo"]
__license__ = "MIT"
__copyright__ = "Copyright 2022, CUISSET Mattéo"
__status__ = "dev"


#=============================== ZONE PRINCIPALE ===============================
from .logger import Logger
from .log_manager import LogManager
from .debug_system import Config, DebugSys, Levels, Types

__all__ = ["Logger", "LogManager", "DebugSys", "Config", "Levels", "Types"]
