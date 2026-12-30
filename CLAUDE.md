# Working in this repo

- Public repository. No student work, names, feedback or graded material, and no Georgia Tech branding.
- `index.html` and `exam/index.html` are built. Edit `src/page.html` (page, lessons, order, creative builds), `src/skills.json` or `src/pictures/`, then run `python3 build.py` and `node check.cjs`.
- Each box in the flowchart is a lesson. Its skills come from `src/skills.json` by lesson code, such as `PR`. That file is a copy of `src/modeling_buddy/skills/skills.json` in `me2110/me1670`. Change it there first, then copy it here.
- Tutorials and explainers stay hosted at `https://me1670.martinjacobson.com/`. Link to them, never copy them here. A lesson that is not live is marked `soon`.
- Lesson ids, build ids and the storage key `cswp-draft-1` hold learners' saved progress. Do not rename them after launch.
- Answers and solution pages can be linked openly (Marty, Dec 29, 2026).
- Core lessons teach new skills and carry a number. Side quests (`q` in each stage) are optional practice with skills already taught, never the only place a skill is needed. Keep the two apart.
- Timed exams: `src/exam.html` (page), `src/exams.json` (questions, answers, tolerances) and `exam/drawings/`. `build.py` writes `exam/index.html`. Run `node check-exam.cjs` after a change. Answers and drawings come from `src/itembank/families/` and `src/steps/s67_a2_brake_rotor.py` in `me2110/me1670`. The Screw Bit question 1 mass is the course answer (3.33 g), and the longer versions add 0.2432 g for each mm of the 6 mm hexagon.
- The Hex Key and Screw Bit are here with Marty's OK (Dec 29, 2026). Governor is a proctored course quiz and stays out until he asks for it. Other course drawings go here only with his OK.
- Leaderboard: posting is optional, only attempts with every answer correct are ranked. The storage key `cswp-exams-1` holds each learner's times. Do not rename it after launch.
- Text for learners: no en or em dashes, proper engineering terms, short sentences.
- The site is called SolidWorks for Everybody (Marty, Dec 29, 2026).
