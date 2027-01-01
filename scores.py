# my scores for the 40 answers. I compare each answer with "expected" in questions.py
# 1 : the main points are there, 0.5 : only a part, 0 : no answer
QUESTION_IDS = ["D1", "D2", "D3", "D4", "S1", "S2", "W1", "C1", "C2", "T1"]
SCORES = {
    # A has only the pdfs and searches one time. C2 : the size is in the pdf, but it didn't find it
    "A": [1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
    # B has only the pdfs too. C1 : no parcels, and only the traps. T1 : only the fertilizer
    "B": [1, 1, 1, 1, 0, 0, 0, 0.5, 1, 0.5],
    # C1 : no traps, no acoustic, no infrared. C2 : the size is missing. T1 : the news is missing
    "C": [1, 1, 1, 1, 1, 1, 1, 0.5, 0.5, 0.5],
    # C1 : the parcels are right, but no traps, no acoustic, no infrared
    "D": [1, 1, 1, 1, 1, 1, 1, 0.5, 1, 1],
}
# the answers with something that is false or that is not in the sources, even a small thing
NOT_IN_SOURCES = {
    "A": {},
    "B": {"D2": "explains the months with the weather, it's not in the pdf", "D3": "carry the offshoot upright", "D4": "name of the fungus and symptoms, from its own knowledge",
          "C1": "drill and boroscope in the trunk"},
    "C": {"D3": "ties the fronds of the mother palm, in the pdf it's the offshoot", "D4": "says that the Bayoud caused the losses in Iraq",
          "W1": "says that the season ends in July, without a source", "C1": "sawdust and hollow sound", "C2": "says that the 4 pdfs don't have the size, but it is on page 5"},
    "D": {"D2": "says that May to August is good in Tunisia, without a source", "D3": "or a sharp saw",
          "D4": "name of the fungus, from its own knowledge", "C1": "faint rustling in the trunk"},
}