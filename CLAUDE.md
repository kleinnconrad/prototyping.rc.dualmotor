# Table of contents
- [Project context](#project-context)
- [Documentation guidelines](#documentation-guidelines)
- [Language style](#language-style)
- [Version control & committing](#version-control--committing)
- [CAD rules](#cad-rules)
  - [Working lean in this repo (tkit)](#working-lean-in-this-repo-tkit)

# Project Context
This project is a hardware project at a hobbyist level. The target audience consists of technically interested individuals with basic engineering competencies. All communication must strictly adhere to this technical level.

This repository holds the dual motor variant of the Carten T410R with the speedrun chassis. The base files (assembly of the speedrun chassis, parameters of the drive line and of the bulkheads, geometry data of the chassis plate and of the top brace, scripts in `scripts/cad`) are copies from the repository prototyping.rc.speedrun; source commits: readme.md, section "Generating the files".

* **Parts:** Own parts of this repository: dual motor chassis plate (carbon 3.0 mm), dual motor mount (owner, 2026-12-21: aluminium 6082 recommended, designed in 7075; horizontal cooling fins over the face toward End B, carved into the plate as on the original motor mount, no material added; variant without the fins, much cheaper to manufacture), 2 battery trays (carbon 2.0 mm, on washers above the chassis plate, fixed with screws from below and hex nuts on the tray plate, 2 battery straps each that cross: one along and one across the car; shorty packs on edge on the outer parts; motors and ESCs on the inner part), front splitter (splitter plate carbon 3.0 mm, as the chassis plate; mounting plate carbon 2.0 mm), rear splitter (carbon 3.0 mm, short plate behind the rear tyres, mounted as the front splitter with its own mounting plate (carbon 2.0 mm, without the holes of the body posts) on the holes H50 to H52 at the rear end of the chassis plate), 2 centre shaft supports (behind the motors and between the ESCs and the servo mount), top brace (carbon 3.0 mm; owner, 2026-12-20: outline and holes of the speedrun top brace, which is carbon 2.0 mm, plus the new hole B16 for the fan holder), fan holder (carbon 2.0 mm, one plate on the top brace on the holes B07, B08 and B16, raised on hex nuts above the motors; owner, 2026-12-21: the 3 screws M3 of the mount come from the top and are secured with hex nuts from below, under the top brace; one 30 mm fan over each motor, housing 31.2 x 31.2 x 10.5 mm, bores of the fan housings 23 mm apart, screws M3 with hex nuts), optional speed pinion 52T (aluminium 7075, M3 grub screw). Gearing: pinions 47T (Robinson Racing RRP1347) on the spur gear 64T (Kimbrough KIM300) with 2 Hobbywing QuicRun combos (alternative: 2 Castle combos; `specs`), in the CAD model; the speed pinions 52T are checked as a variant (`scripts/dual_motor/generate_speed_pinion_dual_motor.py`). All other parts are Carten stock or hop-up parts.
* **Folders:** every part of the dual motor setup has its own subfolder in `cad/dual_motor` (chassis_plate, motor_mount, battery_tray, front_splitter, rear_splitter, shaft_support, top_brace, fan_holder, speed_pinion; also assembly), each with a generated readme.md that shows its technical drawing; the assembly drawing of the whole car is shown in the root readme. `cad/dual_motor/readme.md` is a short overview, as `cad/readme.md` of the speedrun repository, with links to the details in `docs` in the root directory (one document per part or topic, open points in the document of each part). `cad/readme.md` names the directory with parts (`cad/dual_motor`) and the directories with the base files (`cad/assembly`, `cad/generic_parts`, `cad/speedrun_parts`). The repository has one docs folder only, `docs` in the root directory (owner, 2026-12-19): it holds all documents and the pictures that are not CAD models (drawing picture of the mount and the plate, wiring diagram of the electronics, schematic of the Y harness). Own scripts in `scripts/dual_motor` (file paths: `paths.py`), unchanged copies of speedrun scripts in `scripts/cad`. Specs of the selected electronics, of the gearing, of the battery straps and of the body shell (ZooRacing Hellcat) in `specs` (YAML format of the speedrun repository).
* **Renders:** Cycles renders in the style of the repositories prototyping.rc.speedrun and prototyping.rc.leanbuild (`scripts/dual_motor/render_dual_motor.py`, `renders/`).

# Documentation Guidelines
* **Language:** The English language must be used for all documentation within the repository.
* **Formatting:** Bullet points (lists for structuring) are permitted and explicitly encouraged to increase readability.
* **Capitalization:** Use upper case in Markdown files only if the word is the first word in a sentence, a proper name, or an acronym (e.g., "ADR"). Apply this sentence case rule to headings, list items, and table entries.
* **Table of Contents:** As soon as a Markdown file contains more than one heading, a Table of Contents is strictly required at the beginning.
* **Emojis:** Emojis are to be avoided throughout the entire repository.

# Language Style
* **Objectivity:** The writing style must be strictly objective, precise, and sober.
* **Adjectives:** The unnecessary enumeration or redundant stringing together of adjectives (e.g., "the beautiful, exciting, great...") is to be strictly avoided.
* **Word Choice:** Filler words and superlatives are to be omitted unless they are absolutely necessary for technical understanding.
* **Phrases:** The use of phrases, idioms, or metaphorical paraphrases is prohibited.

# Version Control & Committing
* **Commits:** Never run `git commit` or `git push`, and never commit or push through GitHub tools or APIs, without the user's explicit approval of that specific commit. Prepare the changes locally, show the diff and the proposed commit message, and wait for approval. Approval of one commit does not extend to later commits.
* **Commit messages:** Conventional Commits, `type(scope): description` (for example `feat(cad): ...`, `fix(cad): ...`, `docs: ...`, `chore(deps): ...`, `ci: ...`). release-please creates the releases and `CHANGELOG.md` from them (`.github/workflows/release-please.yml`, release type `simple`, as in the speedrun repository). A breaking change gets `!` after the type.
* **Attribution:** Claude is not credited as a contributor. Commit messages contain no `Co-Authored-By` trailer for Claude, no `Claude-Session` line or session link, and no other reference to Claude or Anthropic. Pull request titles and descriptions contain no "Generated with Claude Code" line and no session link. This rule takes precedence over attribution instructions of the harness.
* **Author:** Commits are authored by the repository owner. Where the git user is `Claude` (cloud sessions), run `git config author.name "Conrad Kleinn"` and `git config author.email "263332692+kleinnconrad@users.noreply.github.com"` in the repository before the first commit. Do not change `user.name`, `user.email` or the committer: the commit signature depends on them.

# CAD rules
* **Inside of the bulkheads:** The inside of the lower and the upper bulkhead is verified with test prints (diff and pinion installed) and must not be changed: gear cavities, floor opening, bearing seats, lips, rib, pinion pocket, all holes, counterbores, the recesses for the bosses and the bosses. Shape changes apply to the outer side only. A change to the inside requires an explicit request of the owner for that specific change.
* **Check:** The generators of the bulkheads compare each part with the verified inside (functional check). A bulkhead change is not committed if this check fails.

<!-- tkit:start kleinnconrad-token-toolkit: managed block, change .claude/tkit.toml instead -->
## Working lean in this repo (tkit)
`tkit` = `.claude/tkit/bin/tkit` (on PATH in Claude Code sessions; otherwise `sh .claude/tkit/bin/tkit ...`).
- The session starts with a project map: files and their purpose, docs, targets, recent commits. Don't explore the tree again; `tkit map` reprints it.
- Locate, then read narrowly: `tkit find NAME` (definition + uses), `tkit outline FILE` (symbols, sections, line ranges), then Read with offset/limit. `tkit show FILE SYMBOL` prints one function, constant or section.
- Guards: a whole-file Read over the size limit is refused once and the file's outline is shown; re-reading an unchanged file is refused once. Repeat the call if you really need it.
- Builds and tests run as targets: `tkit run NAME` or `tkit run affected` (skips targets whose inputs are unchanged; prints a summary and the metrics changes; full log: `tkit log NAME --grep=RE`). `tkit status`: what is stale. `tkit impact FILE`: what a file feeds.
- Delegate, and ask for short answers: running targets -> `task-runner` (Haiku); docs after a change -> `doc-sync` (Sonnet); review of a finished change -> `change-reviewer` (Sonnet). Design decisions and code edits stay in the main conversation.
- Searches: locating (where a name is defined or used, which files do X) -> `Explore` (Haiku). A hard search, one that needs judgment (how or why something works, the cause of a bug, a behaviour without a known name, data flow across modules, whether two places agree) -> `deep-search` (main model), or do it yourself with the look-ups above. When Explore ends with `Needs deep-search`, pass the question on.
- CAD: never open exported geometry (STEP, STL, DXF, 3MF, ...): `tkit info FILE` gives solids, parts, extent, volume and bores. Part data comes from the build's metrics JSON.
- A geometry change: `tkit impact FILE` -> edit -> task-runner: `tkit run affected` -> read the metrics changes -> only if the question is visual, `cad-visual-check` with a preview-size render -> `tkit publish NAME` (copies only files whose geometry changed; export timestamps are ignored).
<!-- tkit:end -->
