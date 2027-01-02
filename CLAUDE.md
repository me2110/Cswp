# Working in this repo

- The site's address is `https://freecswp.com/` (`CNAME`, Marty, Jan 2, 2027, who bought the domain before launch), on GitHub Pages from `main`. Progress is stored in the browser for that address, so never change it after launch. A move to another host keeps the address. `me1670.martinjacobson.com` is a different site.
- Public repository. No student work, names, feedback or graded material, and no Georgia Tech branding.
- `index.html`, `exam/index.html` and `quest/index.html` are built. Edit `src/page.html` (page, lessons, order, creative builds), `src/skills.json` or `src/pictures/`, then run `python3 build.py` and `node check.cjs`.
- The skills of a lesson come from `src/skills.json` by lesson code, such as `PR`. That file is a copy of `src/cert_matrix/skills.json` in `me2110/me1670`. Change it there first, then copy it here.
- Tutorials and explainers stay hosted at `https://me1670.martinjacobson.com/`. Link to them, never copy them here. A lesson that is not live is marked `soon`.
- Lesson ids, build ids and the storage key `cswp-draft-1` hold learners' saved progress. Do not rename them after launch.
- Answers and solution pages can be linked openly (Marty, Dec 29, 2026).
- The site shows one lesson at a time on one path: introduction, lesson, finish (Marty, Dec 31, 2026: "very clean, one lesson at a time ... minimalistic white interface that walks them through one clean path"). Side quests and creative builds appear at the end of a lesson and on the roadmap, never on the path. Keep it white, with one blue button on each screen. The accent is a low saturation blue, never purple (Marty, Dec 31, 2026).
- Each lesson on the roadmap has a ray traced picture, about 100 px tall, in `roadmap/<lesson id>.webp`. A new lesson needs one before `build.py` runs. `src/renders/README.md` says how. The intro coilover is drawn live by `src/coilover.js`. Both asked for by Marty, Dec 31, 2026.
- The path is the lessons in `STAGES` that are not `soon`, in order. A side quest follows the last lesson it needs. A lesson opens inside the page, and in a new tab where a preview blocks that.
- The skills matrix is a separate reference at `https://me1670.martinjacobson.com/cswa/`, linked from the roadmap. Competency groups were tried on this site and removed (Marty, Dec 31, 2026).
- Core lessons teach new skills and carry a number. Side quests (`q` in each stage) are optional practice with skills already taught, never the only place a skill is needed. Keep the two apart.
- Modeling Buddy commands are links on the lessons that teach their skills. `ALSO` in `src/page.html` places a command that no lesson's skills name, on a lesson, a side quest or a creative build. `src/buddy.json` and `src/pictures/buddy-*` are read from the hosted page by `buddy.cjs`, never edited by hand.
- Timed exams: `src/exam.html` (page), `src/exams.json` (questions, answers, tolerances) and `exam/drawings/`. `build.py` writes `exam/index.html`. Run `node check-exam.cjs` after a change. Their values and drawings come from `src/itembank/families/` and `src/steps/s67_a2_brake_rotor.py` in `me2110/me1670`. The Screw Bit question 1 mass is the course answer (3.33 g), and the longer versions add 0.2432 g for each mm of the 6 mm hexagon.
- The Hex Key and Screw Bit are here with Marty's OK (Dec 29, 2026). Governor is a proctored course quiz and stays out until he asks for it.
- Leaderboard: posting is optional, only attempts with every answer correct are ranked. The storage key `cswp-exams-1` holds each learner's times. Do not rename it after launch.
- Side quest pages: `src/quest.html` (page), `src/quests.json` (steps, drawings, answers as accepted ranges) and `quest/files/`. Marty said yes to publishing his side quest drawings (Dec 29, 2026). Run `node check-quest.cjs` after a change. A question with `fam` and `bank` draws its values from an ME1670 item bank, and `sync.py --apply` fills `bank`. With `shape`, each version also names its own drawing in the quest's `sheets`.
- Never publish files that belong to someone else. Chain Assembly and Equations use Dassault sample exam questions, so link to the official exam. The 3D Sketching figure is by CADNurd_ on Reddit. McMaster-Carr models are linked, never copied. The drawings of the otoscope head, Speed Challenge 4 and Speed Challenge 5 were saved under another person's account, so they wait for Marty's word.

## Keeping in sync with ME1670

- `me2110/me1670` is the master for skills, item banks, drawings and quiz answers. Never fix a number or a drawing only here.
- Clone `me1670`, `me1670-assets` and `me1670-tutorials` beside this folder and run `python3 sync.py` at the start of a session here, and after any ME1670 merge that touches a lesson, quiz, drawing or item bank.
- `sync.py --apply` copies skills, item bank values, drawings and pictures. A changed quiz script or a new tutorial page needs a decision: read the change, update `src/quests.json`, `src/exams.json` or `src/page.html`, then run `sync.py --reviewed`.
- When a `soon` lesson goes live, `sync.py` reports its page. Give the lesson its address and picture, and keep its id.
- After a sync, run `build.py`, `check.cjs`, `check-exam.cjs`, `check-quest.cjs` and `check-links.py`.

## Text and names
- Text for learners: no en or em dashes, proper engineering terms, short sentences.
- The site is called SolidWorks for Everybody (Marty, Dec 29, 2026).
