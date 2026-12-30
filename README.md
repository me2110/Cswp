# SolidWorks for Everybody

A free, self-paced SOLIDWORKS course: a flowchart of tutorials, the skills each one teaches, saved progress and creative builds.

- The tutorials and explainers are hosted at https://me1670.martinjacobson.com/. This site links to them.
- Independent course by Marty Jacobson. Not affiliated with or endorsed by Dassault Systèmes. SOLIDWORKS, CSWA and CSWP belong to Dassault Systèmes.

## Build

`python3 build.py` writes `index.html`, `exam/index.html` and `quest/index.html` from `src/`. `check.cjs`, `check-exam.cjs` and `check-quest.cjs` (run with node) test the map, the timed exams and the side quests. `check-links.py` tests every link. `sync.py` lists what changed in ME1670 since the last update.
