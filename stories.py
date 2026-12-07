"""Hand-written context the results data can't tell: crashes, injuries, comebacks, facts.

Each incident points at a race weekend (year + the API's event short name) so the page
can show what the data says happened in that race next to the story.
"""

from __future__ import annotations

# kind: injury | crash | controversy | comeback | title
INCIDENTS = [
    {"year": 2011, "short": "MAL", "kind": "injury", "title": "Sepang practice crash, double vision",
     "text": "A crash in practice at the Malaysian GP damaged a nerve and left him with double vision. He missed "
             "the last two races and Stefan Bradl took the Moto2 title. Eye surgery in early 2012 fixed it."},
    {"year": 2012, "short": "VAL", "kind": "comeback", "title": "From the back of the grid to the win",
     "text": "A grid penalty sent him to the very back for the Moto2 finale in Valencia. He was leading within "
             "a handful of laps and won, as the newly crowned Moto2 champion."},
    {"year": 2013, "short": "ITA", "kind": "crash", "title": "Mugello: off at well over 300 km/h",
     "text": "In practice he ran out of room at the end of the main straight and jumped off at well over "
             "300 km/h, one of the fastest crashes ever survived in MotoGP. He walked away, then crashed again in the race."},
    {"year": 2013, "short": "AUS", "kind": "controversy", "title": "Disqualified at Phillip Island",
     "text": "Tyre safety rules forced a mandatory bike swap. He came in a lap too late and was shown the black "
             "flag, the only disqualification of his MotoGP career. He still won the title two races later."},
    {"year": 2015, "short": "MAL", "kind": "controversy", "title": "The Sepang clash with Rossi",
     "text": "After a fierce fight, contact with Valentino Rossi sent him to the ground. Rossi was penalised and had "
             "to start the finale from the back; the rivalry never recovered."},
    {"year": 2018, "short": "ARG", "kind": "controversy", "title": "Argentina: penalties and contact",
     "text": "A chaotic race in Termas: a ride-through for his start, then contact with Rossi that brought a time "
             "penalty and dropped him out of the points."},
    {"year": 2020, "short": "SPA", "kind": "injury", "title": "Jerez: the broken right arm",
     "text": "Charging back through the field in the season opener he highsided and broke his right humerus. He "
             "tried to race again days later, then the plate failed. Three operations and a lost season followed."},
    {"year": 2021, "short": "POR", "kind": "comeback", "title": "Back after 9 months",
     "text": "His return at Portimão, still far from fit, ended in tears of relief after the flag."},
    {"year": 2021, "short": "GER", "kind": "comeback", "title": "Sachsenring: the first win back",
     "text": "His first win since 2019 came, of course, at the Sachsenring."},
    {"year": 2021, "short": "ALR", "kind": "injury", "title": "Training crash, double vision again",
     "text": "An off-road training accident brought the double vision back. He missed the last two races of 2021."},
    {"year": 2022, "short": "INA", "kind": "injury", "title": "Mandalika warm-up highside",
     "text": "A violent highside in warm-up left him concussed with double vision. He missed Indonesia and Argentina."},
    {"year": 2022, "short": "ITA", "kind": "injury", "title": "Fourth operation on the arm",
     "text": "After Mugello he stopped to have his right humerus broken and rotated in the United States, the fix "
             "that finally let him ride freely again. He came back at Aragón."},
    {"year": 2023, "short": "POR", "kind": "crash", "title": "Portimão: hand fracture",
     "text": "Braking into turn 3 he hit Miguel Oliveira and broke a bone in his right hand, missing the next races."},
    {"year": 2023, "short": "GER", "kind": "crash", "title": "Sachsenring: a string of crashes",
     "text": "At the track he used to own he crashed again and again over the weekend and withdrew before the race. "
             "Months later he left Honda after 11 seasons."},
    {"year": 2024, "short": "ARA", "kind": "comeback", "title": "Aragón: winning again on a Ducati",
     "text": "On a year-old Gresini Ducati he dominated Aragón for his first Grand Prix win since 2021."},
    {"year": 2025, "short": "JPN", "kind": "title", "title": "Champion again",
     "text": "With the factory Ducati team he clinched the 2025 title at Motegi, six years after his previous one."},
    {"year": 2025, "short": "INA", "kind": "injury", "title": "Mandalika: shoulder injury",
     "text": "Hit by another rider on the first lap, he injured his right shoulder and missed the rest of the season."},
]

KIND_STYLE = {
    "injury": ("#FF3B1F", "Injury"), "crash": ("#FF9C84", "Crash"), "controversy": ("#F5C542", "Controversy"),
    "comeback": ("#3DDC97", "Comeback"), "title": ("#F5C542", "Title"),
}

FACTS = [
    ("The Ant of Cervera", "His nickname, from his home town in Catalonia and his small frame (169 cm, 64 kg)."),
    ("A champion family", "Younger brother Álex won the Moto3 title in 2014 and Moto2 in 2019, the same years "
                          "Marc won MotoGP: two seasons with two Márquez world champions."),
    ("Rookie champion", "In 2013 he became the first rookie to win the premier class since Kenny Roberts in "
                        "1978, and the youngest premier-class champion ever, beating Freddie Spencer's record."),
    ("Elbow down", "He made dragging the elbow through corners famous, and saving front-end slides on his knee "
                   "and elbow that would put anyone else on the ground."),
    ("Leaving Honda", "After 11 seasons and six MotoGP titles together he left the factory Honda team a year "
                      "early to ride a year-old Ducati for Gresini in 2024."),
]


# The story, told in chapters. Numbers in {braces} are filled in from the results data.
CHAPTERS = [
    {"n": 1, "years": (2008, 2012), "title": "The Ant of Cervera", "kicker": "125cc · Moto2",
     "text": ["He arrived in the 125cc world championship at 15, a tiny kid on a KTM. By his third season, on a "
              "Derbi, he was world champion with {wins_2010} wins.",
              "In Moto2 he hunted down the leaders until a practice crash at Sepang left him with double vision and "
              "handed the 2011 title to Stefan Bradl. He came back from eye surgery and won the 2012 crown."]},
    {"n": 2, "years": (2013, 2014), "title": "The rookie who beat everyone", "kicker": "Repsol Honda",
     "text": ["Honda put the 20-year-old straight into its factory team. He won his second MotoGP race, in Austin, "
              "and became the youngest premier-class champion and the first rookie to take the title since 1978.",
              "Then 2014: he won the first ten races in a row and finished the year with {wins_2014} wins."]},
    {"n": 3, "years": (2015, 2019), "title": "The dynasty", "kicker": "Four titles in a row",
     "text": ["2015 slipped away in crashes and the bitter Sepang clash with Valentino Rossi. What followed was "
              "four straight titles, each won differently: consistency in 2016, the long duel with Dovizioso in "
              "2017, control in 2018.",
              "And 2019, total domination: {points_2019} points, first or second in every race he finished."]},
    {"n": 4, "years": (2020, 2023), "title": "The fall", "kicker": "Injury, surgery, doubt",
     "text": ["At Jerez in July 2020 he broke his right arm. A rushed return, a failed plate and three operations "
              "cost him the season, and the arm needed a fourth operation in 2022 before he could ride freely.",
              "Double vision struck twice more. The Honda fell away from the front, and after two winless seasons "
              "he walked away from the factory team after 11 years."]},
    {"n": 5, "years": (2024, 2025), "title": "Reborn in red", "kicker": "Gresini · Ducati Lenovo",
     "text": ["He gave up a factory seat for a year-old Ducati at Gresini. At Aragón he won again, {gap_days:,} "
              "days after his previous victory.",
              "In 2025 the factory Ducati team gave him the bike to match his talent: {wins_2025} Grand Prix wins, "
              "{sprint_wins_2025} sprint wins and a seventh MotoGP title, six years after the sixth."]},
    {"n": 6, "years": (2026, 2026), "title": "The last lap", "kicker": "The final season",
     "text": ["His final season: {wins_last} Grand Prix wins and {pos_last} in the championship.",
              "His last Grand Prix was {last_event} on {last_date}: {last_result}. After {seasons} seasons, "
              "{starts} Grand Prix starts and {titles} world titles, number 93 stepped off the bike."]},
]
