#=============================== IMPORTS ZONE ===============================

#=============================== INIT ZONE ===============================
__version__ = "3.4.6"
__authors__ = ["CUISSET Mattéo"]
__license__ = "MIT"
__copyright__ = "Copyright 2022, CUISSET Mattéo"
__status__ = "dev"


#=============================== MAIN ZONE ===============================
from .logger import Logger
from .log_manager import LogManager
from .debug_system import Config, DebugSys, Levels, Types

__all__ = ["Logger", "LogManager", "DebugSys", "Config", "Levels", "Types"]
