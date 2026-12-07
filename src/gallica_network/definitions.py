from __future__ import annotations


PERIODS = [
    (1812, 1814, "1812–1814"),
    (1815, 1817, "1815–1817"),
    (1818, 1819, "1818–1819"),
    (1820, 1821, "1820–1821"),
    (1822, 1823, "1822–1823"),
    (1824, 1825, "1824–1825"),
]

# label, type, regular expressions. Text is lowercased and stripped of accents
# before these patterns are applied.
ENTITIES = {
    "alexander_i": ("Александр I", "person", [r"empereur\s+alexandre", r"alexandre\s+(?:i\b|1er|premier)", r"czar\s+alexandre", r"tsar\s+alexandre"]),
    "holy_alliance": ("Священный союз", "institution", [r"sainte\s*[- ]?alliance", r"alliance\s+sainte", r"alliance\s+sacree", r"alliance\s+chretienne"]),
    "napoleon": ("Наполеон", "person", [r"napoleon", r"bonaparte"]),
    "louis_xviii": ("Людовик XVIII", "person", [r"louis\s+(?:xviii|18)", r"roi\s+de\s+france"]),
    "charles_x": ("Карл X", "person", [r"charles\s+(?:x\b|10)"]),
    "metternich": ("К. Меттерних", "person", [r"metterni(?:ch|k)", r"metter[nm]ich"]),
    "castlereagh": ("Р. Каслри", "person", [r"castlereagh", r"castlereag", r"lord\s+castel"]),
    "canning": ("Дж. Каннинг", "person", [r"canning"]),
    "talleyrand": ("Ш.-М. Талейран", "person", [r"talleyrand", r"prince\s+de\s+benevent"]),
    "nesselrode": ("К. В. Нессельроде", "person", [r"nesselrode"]),
    "capodistrias": ("И. Каподистрия", "person", [r"capo\s*d.?istria", r"kapodistr"]),
    "richelieu": ("А.-Э. Ришелье", "person", [r"duc\s+de\s+richelieu", r"richelieu"]),
    "wellington": ("А. Веллингтон", "person", [r"wellington"]),
    "francis_i": ("Франц I", "person", [r"empereur\s+francois", r"francois\s+(?:i\b|premier).{0,30}autrich", r"empereur\s+d.autriche"]),
    "frederick_william": ("Фридрих Вильгельм III", "person", [r"frederic.{0,12}guillaume", r"roi\s+de\s+prusse"]),
    "george_iv": ("Георг IV", "person", [r"george\s+(?:iv|4)", r"prince\s*[- ]?regent"]),
    "ferdinand_vii": ("Фердинанд VII", "person", [r"ferdinand\s+(?:vii|7)", r"roi\s+d.espagne"]),
    "ferdinand_naples": ("Фердинанд I Неаполитанский", "person", [r"ferdinand.{0,35}(?:naples|deux.?siciles)", r"roi\s+de\s+naples"]),
    "pope": ("Папа Римский", "person", [r"le\s+pape", r"pape\s+pie", r"souverain\s+pontife"]),
    "mahmud_ii": ("Махмуд II", "person", [r"mahmoud", r"mahmu[dt]", r"grand\s+seigneur", r"sultan"]),
    "ypsilanti": ("А. Ипсиланти", "person", [r"ypsilanti", r"ipsilanti"]),
    "krudener": ("В. Крюденер", "person", [r"krudener", r"krudner"]),
    "la_harpe": ("Ф.-С. Лагарп", "person", [r"la\s*harpe", r"lagarpe"]),
    "russia": ("Россия", "state", [r"russie", r"russe?s?", r"empire\s+russe"]),
    "france": ("Франция", "state", [r"france", r"francais", r"francaise"]),
    "austria": ("Австрия", "state", [r"autriche", r"autrichien"]),
    "prussia": ("Пруссия", "state", [r"prusse", r"prussien"]),
    "britain": ("Великобритания", "state", [r"angleterre", r"grande\s*[- ]?bretagne", r"britannique"]),
    "spain": ("Испания", "state", [r"espagne", r"espagnol"]),
    "portugal": ("Португалия", "state", [r"portugal", r"portugais"]),
    "naples": ("Неаполь", "state", [r"naples", r"napolitain", r"deux\s*[- ]?siciles"]),
    "piedmont": ("Пьемонт", "state", [r"piemont", r"piedmont", r"sardaigne"]),
    "greece": ("Греция/греки", "state", [r"grece", r"grecs?", r"hellen"]),
    "ottoman": ("Османская империя", "state", [r"ottoman", r"turquie", r"turcs?", r"sublime\s+porte"]),
    "quadruple_alliance": ("Четверной союз", "institution", [r"quadruple\s+alliance", r"alliance\s+quadruple"]),
}


EVENTS = {
    "paris_1814": ("Первый Парижский мир", [r"traite\s+de\s+paris", r"paix\s+de\s+paris"]),
    "vienna": ("Венский конгресс", [r"congres\s+de\s+vienne"]),
    "paris_1815": ("Второй Парижский мир", [r"second\s+traite\s+de\s+paris", r"traite\s+du\s+20\s+novembre"]),
    "aachen": ("Аахенский конгресс", [r"congres\s+d.aix", r"aix\s*[- ]?la\s*[- ]?chapelle"]),
    "troppau": ("Троппауский конгресс", [r"congres\s+de\s+troppau", r"troppau"]),
    "laibach": ("Лайбахский конгресс", [r"congres\s+de\s+laybach", r"laybach", r"laibach"]),
    "verona": ("Веронский конгресс", [r"congres\s+de\s+verone", r"verone"]),
    "spanish_rev": ("Испанская революция", [r"revolution\s+d.espagne", r"revolution\s+espagnole"]),
    "neapolitan_rev": ("Неаполитанская революция", [r"revolution\s+de\s+naples", r"revolution\s+napolitaine"]),
    "greek_rev": ("Греческое восстание", [r"insurrection\s+grec", r"revolution\s+grec", r"cause\s+des\s+grecs"]),
}


EVENT_ORDER = list(EVENTS)

