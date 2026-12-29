# the 10 questions of the comparison, written before the runs
# sources = where the answer is, expected = what a good answer must say
QUESTIONS = [
    # D : the answer is only in my pdfs
    {"id": "D1", "sources": ["documents"], "question": "How many eggs does a female red palm weevil lay?",
     "expected": "200 to 300 eggs (Red_Palm_Weevil_Factsheet_2024.pdf p.6)"},
    {"id": "D2", "sources": ["documents"], "question": "Which months are good to take the baby plants off the mother date tree?",
     "expected": "May through August (2002-3217.pdf p.2, DatePalm_DateGardening.pdf p.4)"},
    {"id": "D3", "sources": ["documents"], "question": "How do you remove an offshoot from the mother palm and how should you take care of it after planting?",
     "expected": "show the roots, tie the fronds, cut with hammer and chisel, plant slightly deeper, keep watered but let it dry a bit"},
    {"id": "D4", "sources": ["documents"], "question": "What is the Bayoud disease?",
     "expected": "microbial disease, kills 95 percent of the palms of an area, North Africa (DatePalm_DateGardening.pdf p.2)"},
    # S : only in farm.db
    {"id": "S1", "sources": ["sql"], "question": "What was the total harvest of Deglet Nour on our farm in 2025, in kg?",
     "expected": "17780 kg"},
    {"id": "S2", "sources": ["sql"], "question": "Which parcel of our farm had the highest harvest per palm in 2026?",
     "expected": "Oasis Sud, 65 kg per palm"},
    # W : only on the web
    {"id": "W1", "sources": ["web"], "question": "How many tonnes of dates did Tunisia export in the 2025/2026 season?",
     "expected": "144.1 thousand tonnes after 10 months (ONAGRI, august 2026), about 150 000 in september 2026"},
    # C : 2 sources are needed
    {"id": "C1", "sources": ["sql", "documents"], "question": "Which of our parcels got no treatment in 2026, and how can we detect the red palm weevil there?",
     "expected": "Douz Est and Chenini, pheromone traps, acoustic detection or infrared systems"},
    {"id": "C2", "sources": ["documents", "web"], "question": "How big is an adult red palm weevil according to our documents, and is this pest present in Tunisia?",
     "expected": "about 35 mm long and 10 mm wide (Red_Palm_Weevil_Factsheet_2024.pdf p.5), present in Tunisia since 2011 but only in some areas (gd.eppo.int/taxon/RHYCFE/distribution/TN)"},
    # T : the 3 sources are needed
    {"id": "T1", "sources": ["sql", "documents", "web"], "question": "Which variety did we harvest the most in 2026, how much nitrogen fertilizer do the documents advise for palms, and what is the latest news about Tunisian date exports?",
     "expected": "Deglet Nour (17070 kg), 1.5 lbs N per 100 sq. ft. 4 times a year or 1 lb 6 times a year, a news of november or december 2026 with its link, like the late harvest (freshplaza)"},
]