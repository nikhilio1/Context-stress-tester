"""
filler.py

Background text made by code, so the app needs no copied articles.

Why: the tests hide a made-up fact inside a long, ordinary-looking text. That text used to come from Wikipedia
articles, which cannot simply be redistributed with a deployed app. This module writes plain encyclopedia-style
paragraphs about invented places, people and trades instead. It is original, free to share, and can be any length.

Rules this text follows, so it never disturbs a test:
  * the same text every time (fixed seed), and a shorter text is always the start of a longer one;
  * no codes like "AB-1234" and never the words "code" or "station", so nothing in it looks like a hidden fact;
  * none of the colour/object names the hidden facts use (Amber, Harbor, ...), so a hidden name stays unique;
  * every paragraph is made of full sentences ending in ". ", which is where facts are slotted in.
"""

import random

SEED = 20240

_PLACES = ["Marrow Vale", "Tessel Bay", "North Corran", "Lowmere", "Ashgrove", "Pellam Heath", "Dunsworth", "Calder Fen",
           "Hatherley", "Brindle Cross", "Orsmere", "Wickhollow", "Stannick", "Ferrowdale", "Quillon", "Thornby",
           "Larkwater", "Sedgemoor Reach", "Ironbridge Green", "Mallory Sound", "Penhallow", "Kelsey Down", "Rookwood",
           "Ellesby", "Tarn Hollis", "Greywick", "Moresby Cross", "Falconer Ness", "Holm Arden", "Westcombe"]
_FIRST = ["Alder", "Bronwen", "Cormac", "Delphine", "Edric", "Fenella", "Gareth", "Honor", "Isolde", "Jasper", "Kira",
          "Lucan", "Marguerite", "Nils", "Oriel", "Percival", "Rowena", "Silas", "Tamsin", "Ulric", "Verity", "Wystan",
          "Xanthe", "Yvaine", "Zora", "Hollis", "Imogen", "Joss", "Leofric", "Maren"]
_LAST = ["Ashdown", "Blackwood", "Carrow", "Denholm", "Eastley", "Fairweather", "Gladwin", "Hartnell", "Ingleby",
         "Jarrow", "Kingsley", "Lockhart", "Merriweather", "Northcott", "Oakshott", "Pemberton", "Quennell", "Radley",
         "Stanhope", "Thackwell", "Underhill", "Vance", "Wetherby", "Yardley", "Zouch", "Brightwell", "Coldwell"]
_TRADES = ["weaving", "salt panning", "clockmaking", "barley farming", "boat building", "glass blowing", "tanning",
           "beekeeping", "rope making", "stone cutting", "orchard keeping", "pottery", "printing", "cheese making",
           "dyeing", "ironwork", "lace making", "peat cutting", "bell founding", "map engraving"]
_THINGS = ["market hall", "weir", "chapel", "ferry crossing", "lighthouse", "guildhall", "granary", "bridge",
           "almshouse", "windmill", "schoolhouse", "tollgate", "library", "watchtower", "assembly room", "fish quay",
           "cloth exchange", "water tower", "lock keeper's cottage", "observatory"]
_ADJ = ["old", "narrow", "broad", "quiet", "crowded", "sheltered", "windswept", "ancient", "modest", "prosperous",
        "remote", "busy", "elegant", "plain", "restored", "weathered", "celebrated", "overlooked", "steep", "low-lying"]
_VERBS_PAST = ["built", "restored", "extended", "surveyed", "endowed", "rebuilt", "repaired", "designed", "inspected",
               "recorded", "moved", "enlarged", "reopened", "painted", "documented"]
_REASONS = ["after a long dispute over the cost", "to serve the growing number of visitors",
            "following a harsh winter that damaged the old structure", "with money raised by local families",
            "so that goods could be weighed and sold on the same day", "after several years of careful planning",
            "because the earlier building had become unsafe", "in time for the autumn fair",
            "as part of a wider plan to improve the roads", "once the river had been dredged"]
_FEATURES = ["a clock that runs a few minutes slow", "a carved oak doorway", "a long stone staircase",
             "windows brought from a neighbouring town", "a roof of grey slate", "a small walled garden",
             "a bell that is rung every evening", "painted ceiling beams", "a well that has never run dry",
             "a weathervane shaped like a heron", "thick walls that keep the rooms cool in summer",
             "a courtyard paved with river stones"]
_CLIMATE = ["Winters are mild and wet, and the summer months are usually dry.",
            "Fog is common in the early morning, especially in autumn.",
            "Rainfall is spread evenly through the year, with a slight peak in November.",
            "Strong westerly winds shape the trees along the coast.",
            "The first frosts arrive late, which suits the growers on the southern slopes.",
            "The river floods every few years, and the lower streets are built with raised doorsteps."]
_OPENERS = ["Records from the period suggest that", "Local historians generally agree that",
            "According to the parish accounts,", "Visitors in the nineteenth century noted that",
            "A survey carried out in the following decade found that", "It is widely remembered in the area that"]
_FOODS = ["oat bread", "smoked eel", "plum pudding", "sheep's cheese", "barley broth", "pickled walnuts", "honey cake",
          "salted herring", "apple butter", "root vegetable pie"]
_CLOSERS = ["Few outsiders know the place well, though those who do tend to return.",
            "The arrangement has remained largely unchanged since then.",
            "Much of this is still visible to anyone who walks the main street.",
            "Not everyone in the town approved at the time, and the debate lasted for years.",
            "Several smaller changes followed over the next few decades.",
            "Today it is looked after by a small group of volunteers."]


def _year(rng):
    return rng.randint(1612, 1968)


def _person(rng):
    return f"{rng.choice(_FIRST)} {rng.choice(_LAST)}"


def _sentence(rng):
    place = rng.choice(_PLACES)
    other = rng.choice([x for x in _PLACES if x != place])
    k = rng.randrange(14)
    if k == 0:
        return f"The {rng.choice(_ADJ)} {rng.choice(_THINGS)} at {place} was {rng.choice(_VERBS_PAST)} in {_year(rng)} {rng.choice(_REASONS)}."
    if k == 1:
        return f"{_person(rng)} spent most of a long career in {rng.choice(_TRADES)} at {place}, and trained several apprentices who later moved to {other}."
    if k == 2:
        return f"{rng.choice(_OPENERS)} the {rng.choice(_THINGS)} had {rng.choice(_FEATURES)}."
    if k == 3:
        return f"The population of {place} was recorded as {rng.randint(300, 9400)} at the census of {_year(rng)}, up from {rng.randint(150, 8000)} a generation earlier."
    if k == 4:
        return f"{rng.choice(_CLIMATE)}"
    if k == 5:
        return f"Trade in {rng.choice(_TRADES)} supported about {rng.randint(8, 60)} households in {place} during the {rng.choice(['seventeenth', 'eighteenth', 'nineteenth'])} century."
    if k == 6:
        return f"A traveller who stayed at {place} wrote that the local {rng.choice(_FOODS)} was the best of any town between there and {other}."
    if k == 7:
        return f"The road from {place} to {other} is about {rng.randint(4, 38)} miles long and was {rng.choice(_VERBS_PAST)} {rng.choice(_REASONS)}."
    if k == 8:
        return f"{_person(rng)} {rng.choice(_VERBS_PAST)} the {rng.choice(_THINGS)} in {_year(rng)}, and the work took {rng.randint(2, 14)} years to complete."
    if k == 9:
        return f"Each spring the people of {place} hold a fair where {rng.choice(_FOODS)} and goods from {rng.choice(_TRADES)} are sold."
    if k == 10:
        return f"The {rng.choice(_ADJ)} {rng.choice(_THINGS)} is known for {rng.choice(_FEATURES)}."
    if k == 11:
        return f"In {_year(rng)} the council of {place} voted to leave the {rng.choice(_THINGS)} as it was, despite a petition from {_person(rng)}."
    if k == 12:
        return f"{place} lies {rng.randint(2, 40)} miles from {other}, and the journey once took most of a day by cart."
    return f"Several families in {place} still practise {rng.choice(_TRADES)}, as their ancestors did."


def _paragraph(rng):
    sentences = [_sentence(rng) for _ in range(rng.randint(4, 8))]
    sentences.append(rng.choice(_CLOSERS))
    return " ".join(sentences)


def generate(min_words, seed=SEED):
    """Return at least min_words words of background text. Same seed -> same text; shorter is the start of longer."""
    rng = random.Random(seed)
    parts, words = [], 0
    while words < min_words:
        p = _paragraph(rng)
        parts.append(p)
        words += len(p.split())
    return "\n\n".join(parts)
