from enum import Enum


class Element(Enum):
    PYRO = "Pyro"
    HYDRO = "Hydro"
    ELECTRO = "Electro"
    CRYO = "Cryo"
    GEO = "Geo"


class ActionType(Enum):
    NORMAL_ATTACK = "normal_attack"
    ELEMENT_SKILL = "element_skill"
    ELEMENT_BURST = "element_burst"
    SWITCH_CHARACTER = "switch_character"
