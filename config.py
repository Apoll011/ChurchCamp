from enum import Enum

CLASSE_RESPONSABLE = {
    "0_6": "Vera",
    "7_9": "Tina",
    "10_12": "Suzy",
    "13_15": "Celia",
    "default": "Pr. Eudo",
}

class Point(Enum):
    PRESENCE = 50
    BOOK = 20
    VERSICLE = 30
    PARTICIPATION = 40
    GUEST = 10
    GAME = 15

DEFAULT_ADDRESS = "Mindelo"
DEFAULT_NUMBER = "+238 2315100"

NUMBER_OF_WINNER_BY_CLASS = 6

ENGAGING_POINTS_WEIGHT = 0.7
ENGAGING_PRESENCE_WEIGHT = 0.3