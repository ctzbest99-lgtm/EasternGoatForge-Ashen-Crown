# ASHEN CROWN — Master Fix and Completion Queue

**Created:** 2026-12-14  
**Purpose:** One ordered, evidence-based queue for stabilizing the existing GameMaker project and completing the approved game.  
**Baseline:** Branch created from `main`. This document is a planning change only; it does not modify game code, assets, story data, or saves.

## Operating rules

1. Stabilize the existing build before adding optional features.
2. Treat `game/` as the human-readable GML source of truth and `gamemaker/` as the generated IDE project, except for explicitly documented project metadata.
3. Make one coherent fix per branch/PR. Preserve the source and generated mirror together.
4. Never merge a stacked PR into the wrong base. Confirm the full ancestry and diff against `main`.
5. Never overwrite or delete working assets, rooms, story beats, save compatibility, or canon without explicit owner approval.
6. A passing Python/CI validator is not a GameMaker compile. A ProjectTool load is not a successful F5 launch. A launch is not a playthrough.
7. Mark every test **PASS**, **FAIL**, or **NOT RUN**, with IDE/runtime version, steps, evidence, and logs.
8. Keep existing approved canon: dark medieval fantasy; classic top-down Final Fantasy I-inspired exploration; hybrid encounter presentation; classic ordered four-person active formation; traditional level/equipment/strategy progression; no automatic enemy level scaling by default; Bestiary; eight-act story; Alden Marr's **Ending C — The Last Usurper**, including his three-phase final battle.
9. Preserve Sera and other existing roster/story material while reconciling the repository's five joined characters with the specified four-person core. Do not delete characters to make counts match.
10. Save rules and menu design require owner-level reconciliation: current repository docs describe save crystals in a church/tavern and omit Save/Load from the field Adventure menu, while the master feature brief names Save/Load. Do not silently change save access rules.

## Critical repository-status correction (2026-12-14)

The recent PRs form a stacked chain. Their GitHub state must not be summarized simply as “all merged to main”:

- **#50** was merged with base `main`; it is the project-schema repair on main.
- **#52** was merged into `fix/yyp-load-record-v1`, not directly into main.
- **#53** was merged into `fix/chapter-marker-quotes`, not directly into main.
- **#54** was merged into `fix/item-finalize-scope`, not directly into main.
- **#55** is open and retargeted to `main`; head is `fix/stabilization-display-dialogue-logo`. It contains the seven-commit / 55-file stabilization candidate, including #52–#54 and #58. It is reported clean/mergeable. CI #126 passed for the pre-#58 candidate and CI #128 passed for #58. Owner testing in GameMaker IDE 2026.1.0.27 / Runtime 2026.1.0.28 is still required before merge.
- **#58** was merged into the #55 head branch (not main) after CI #128 passed. It replaces frame-counter menu-open guards with one-Step latches and adds source/mirror regression coverage.

The #55 head is the single integration candidate against `main`. Do not merge it into `main` before the owner completes the GameMaker IDE compile and runtime checklist. Do not force-push or rewrite shared branches.

## Status vocabulary

- **VERIFIED COMPLETE** — acceptance criteria passed in the actual target environment, with recorded evidence.
- **IN PROGRESS** — implementation is actively underway.
- **NEEDS REVIEW** — source exists or a proposed fix exists, but correctness/integration is not established.
- **BLOCKED** — cannot proceed until a dependency, decision, or owner-provided test is available.
- **NOT STARTED** — no implementation evidence yet.

A merged source change may still be **NEEDS REVIEW** for runtime acceptance.

---

# Stage 0 — Build integrity and integration (P0)

## FIX-001 — Establish the exact integration baseline
**Status: IN PROGRESS**

- [ ] Record current `main` SHA and repository tree state.
- [ ] Confirm #50 is present on main.
- [x] Retarget #55 to main; it is now the integration PR for the #52–#55 stabilization chain.
- [x] Confirm #55 is reported clean/mergeable and its CI run #126 passed.
- [x] Review #58 and merge it into the #55 head branch after CI #128 passed.
- [x] Recheck the full diff/ancestry; #55 remains reported clean/mergeable with 7 commits and 55 changed files.
- [ ] Owner tests the combined candidate in GameMaker IDE and records compile/runtime evidence.

**Acceptance:** One reviewable integration PR against main contains the complete stabilization chain and menu input-latch follow-up; the diff and ancestry are documented. Owner IDE/runtime gate still required.

## FIX-002 — GameMaker 2026 project load and compile
**Status: NEEDS REVIEW — loader repair merged; full IDE compile not evidenced**

- [ ] Open `gamemaker/AshenCrown.yyp` in IDE 2026.1.0.27 / Runtime 2026.1.0.28.
- [ ] Confirm all resources load without schema/import errors.
- [ ] Run F5 and capture every compiler error with file, event/script, line and exact message.
- [ ] Fix confirmed compile blockers one at a time in source and generated mirror.
- [ ] Run `python3 validate_gamemaker.py`.
- [ ] Run `python3 tools/sync_gamemaker.py --check`.
- [ ] Run `python3 tools/audit_chapters.py` and `python3 tools/equipment_check.py`.
- [ ] Record IDE/runtime version and outputs in `docs/GAMEMAKER_VERIFICATION.md` and `docs/TEST_PLAN.md`.

**Acceptance:** Project opens, compiles and launches to title in the stated IDE/runtime; all static checks pass; evidence is committed. A ProjectTool-only load is not enough.

## FIX-003 — Startup/item database crash
**Status: NEEDS REVIEW — closure-scope repair exists in stacked PR #53**

- [ ] Verify the `_seen` / `_effects` startup crash is absent on the integrated main build.
- [ ] Verify `scr_item_database()`, `scr_item_finalize()`, `scr_item_validate()` and equipment refresh complete at startup.
- [ ] Verify declared and derived item effects are deduplicated once and in the documented order.
- [ ] Keep the anonymous-function local-capture regression guard active across all GML files.

**Acceptance:** Fresh launch reaches title without exception; item audit reports no invalid/duplicate records; regression suite passes.

## FIX-004 — Display, title screen and opening sequence
**Status: NEEDS REVIEW — #54 is in the stack; #55 is the current follow-up**

- [ ] Test #55's engine-owned application-surface presentation.
- [ ] Verify 320×180 GUI design space remains unchanged in gameplay.
- [ ] Verify windowed size fitting, centering, aspect ratio and no crop/flicker.
- [ ] Verify 1280×720 window crispness.
- [ ] Verify fullscreen at 1920×1080 and 2560×1440.
- [ ] Record softness at 1366×768 / 1600×900 as a known limitation if still present; do not reintroduce surface takeover without HUD conversion and a proven safe path.
- [ ] Verify title logo and all five menu labels are centered, sharp, readable and inside the panel.
- [ ] Verify New Game, Continue, Load Game, Settings and Exit behavior.
- [ ] Verify Z / Enter / Space advances each intro section exactly once.
- [ ] Verify the last intro line hands off to overworld control.
- [ ] Verify the press opening NPC dialogue cannot also advance its first line.

**Acceptance:** All display and title/intro cases in PR #55's manual checklist pass in GameMaker; screenshots and test notes are attached.

---

# Stage 1 — Player-facing gameplay defects (P0/P1)

## FIX-010 — Inventory navigation and item selection
**Status: NEEDS REVIEW — PR #58 merged into #55 integration branch; runtime selection not yet verified**

Previously reported: inventory opens and displays items, but items cannot reliably be selected. Initial source inspection found that both Adventure and Inventory menus still used a global frame-counter equality guard while the dialogue system had moved to a one-Step latch. PR #58 replaces those guards in both menus, keeps source/generated mirrors synchronized, and adds a CI regression test. It is merged into the #55 integration branch; CI #128 passed. This is a defensively scoped fix, not proof that it resolves the full player-reported symptom.

- [ ] Reproduce on a clean save and a save with a populated inventory.
- [ ] Verify up/down row navigation and wrap behavior.
- [ ] Verify selection highlight follows the selected row.
- [ ] Verify item description/details update for the selected item.
- [ ] Verify confirm/cancel behavior and no input leaks to the overworld.
- [ ] Verify empty inventory, one item, full list, key items and materials.
- [ ] Verify keyboard and controller use the same action layer.

**Acceptance:** Every inventory row can be selected, inspected and acted upon as permitted; no cursor lock, double activation or softlock.

## FIX-011 — Field item and potion use
**Status: NEEDS REVIEW — owner-reported defect**

Previously reported: potions work only during battle, not outside battle.

- [ ] Define and enforce each consumable's allowed contexts (field, battle, or both) from item data.
- [ ] Verify a healing item can target an eligible living party member in the field.
- [ ] Verify revival items reject living targets and revive eligible KO targets.
- [ ] Verify MP restoration and status cures in their allowed contexts.
- [ ] Verify invalid target/cancel consumes nothing.
- [ ] Verify successful use consumes exactly one item and updates HP/MP/status/HUD immediately.
- [ ] Verify battle item behavior remains unchanged.
- [ ] Verify unique/quest/material items cannot be used accidentally.

**Acceptance:** Context-appropriate items work outside and inside battle; cancel/invalid use never consumes inventory.

## FIX-012 — Equipment selection and seven equipment slots
**Status: NEEDS REVIEW**

- [ ] Select every slot: Main Hand, Off Hand, Head, Body, Legs, Accessory 1 and Accessory 2.
- [ ] Equip, replace, unequip and cancel without item loss or duplication.
- [ ] Verify class/weapon/armour proficiencies and two-handed/off-hand rules.
- [ ] Verify stat preview matches final derived stats: ATK, DEF, MAG, MDEF, SPD, ACC, EVA, CRIT, HP and MP.
- [ ] Verify refresh never stacks bonuses.
- [ ] Verify all seven slots persist through save/load.
- [ ] Verify all four active characters and reserve behavior.

**Acceptance:** Inventory counts and equipment slots remain consistent; calculated stats match the preview and persist after reload.

## FIX-013 — Adventure menu and navigation
**Status: NEEDS REVIEW**

- [ ] Verify Items, Equip, Party Order, Status, Bestiary and Quests tabs.
- [ ] Verify keyboard and gamepad focus, tab switching, cancel and return paths.
- [ ] Verify menu cannot be opened during blocked dialogue/battle transitions.
- [ ] Reconcile Save/Load requirement against save-crystal-only rule before changing UI behavior.
- [ ] Verify Settings and audio settings persist across restart.

**Acceptance:** Every approved menu feature works; unresolved save/menu design is recorded rather than silently changed.

## FIX-014 — Party order, reserve and four-person battle formation
**Status: NEEDS REVIEW**

- [ ] Verify four active members fit the battle HUD and act in displayed order.
- [ ] Verify Party Order changes the intended slot.
- [ ] Verify fifth joined character remains reserve; preserve Sera and existing roster data.
- [ ] Verify swap-in/swap-out, KO, reserve targeting and XP participation rules.
- [ ] Verify no fifth active member can enter accidentally.
- [ ] Verify the master four-character core (Kael Varyn, Taren, Lyra, Caelan) remains intact in the story/specification.

**Acceptance:** Party order and active/reserve rules work in field, battle, save and load without deleting existing characters.

---

# Stage 2 — Core system regression (P1)

## FIX-020 — Movement, collision and camera
- [ ] Four-direction movement; diagonal normalization if enabled.
- [ ] Walls, solid objects and collision tile layers block correctly.
- [ ] Player cannot leave room bounds.
- [ ] Diagonal wall sliding behaves correctly.
- [ ] Camera follows player without fractional pixel shimmer or boundary exposure.
- [ ] Player/NPC depth sorting and overhead tiles render correctly.
- [ ] No movement during dialogue, menus, battle, transition or defeat.

## FIX-021 — Dialogue, interaction and story triggers
- [ ] NPC/sign/chest/door interaction works only in facing/reach range.
- [ ] Opening input does not skip first line; held input does not skip multiple lines.
- [ ] Dialogue queue recovers from stale `dialogue_open` state.
- [ ] Dialogue callbacks and room handoffs preserve room/spawn data.
- [ ] One dialogue box at a time; cancel/confirm behavior is consistent.
- [ ] Story markers trigger once and do not replay completed scenes.
- [ ] All dialogue IDs and story script hooks resolve.

## FIX-022 — Battle state machine and combat
- [ ] Encounter starts once and returns to the exact prior room/position/facing.
- [ ] Attack, skill, item, Guard, Swap and Escape resolve once per command.
- [ ] Targeting skips KO members and respects classic ordered formation rules.
- [ ] HP/MP remain within bounds; KO actors cannot act.
- [ ] Status effects, resistances, weaknesses and durations behave as documented.
- [ ] Boss phase 2/3 thresholds, messages, buffs and actions fire once, including a hit crossing both thresholds.
- [ ] Victory rewards, XP, gold and drops are granted exactly once.
- [ ] Defeat restores party to approved respawn and applies the documented penalty once.
- [ ] Unknown enemy/group IDs fail safely without crashing.
- [ ] Random encounters respect safe areas, step ranges, grace steps and disable switch.
- [ ] Fixed encounters clear only under their documented rules.

## FIX-023 — Save/load and migration
- [ ] Test new schema v4 save, load, overwrite and three slots.
- [ ] Test sanitized v1/v2/v3 fixtures through migration.
- [ ] Verify level, XP, base/final HP/MP/MAG, equipment, inventory, active party, reserve, flags, quests and room/spawn.
- [ ] Test missing, empty, malformed and corrupt save slots safely.
- [ ] Test Continue when no valid save exists.
- [ ] Test full inventory and seven equipment slots.
- [ ] Test save crystal restrictions and church/tavern interior checks.
- [ ] Run Python fixtures and the in-engine F6 GML migration self-test.
- [ ] Check write safety/atomicity and recovery from interrupted save if not already covered.

## FIX-024 — Shops, crafting, drops and economy
- [ ] Buy/sell quantities, affordability, discounts, cancel and stock gating.
- [ ] No negative gold, duplicated purchase or item loss.
- [ ] Unique drops are awarded once; refused unique drops are not falsely announced.
- [ ] Drop chance and reward messages match actual inventory changes.
- [ ] Crafting validates materials/gold and consumes exactly the recipe quantities.
- [ ] Verify all intended gear tiers have reachable acquisition sources; distinguish built merchants from data-only shops.
- [ ] Confirm prices, sell rate and placeholder values are clearly marked for owner approval.

## FIX-025 — Bestiary and quests
- [ ] Bestiary entry list, seen/defeated tracking, silhouette and illustration pane.
- [ ] All 43 (or current audited count) entries resolve to unique display names and correct art/aliases.
- [ ] Description text fits pane and agrees with approved canon.
- [ ] Quest journal shows correct stage, updates once, persists through save/load.
- [ ] Chapter 1 Find Mira quest and side quests complete without stage regression.
- [ ] No active exit points to an absent room without an intentional blocked placeholder.
- [ ] Quest completion and story flags survive transitions and reload.

## FIX-026 — Audio
- [ ] Listen to title, field, battle, boss, victory and defeat music in GameMaker.
- [ ] Verify room ambience mapping, transitions, loops and no stacking/restarts.
- [ ] Verify SFX trigger once and volume/mute settings persist.
- [ ] Check balance of music, ambience and SFX on speakers/headphones.
- [ ] Verify no missing/unsupported audio resource.

## FIX-027 — Controller and input accessibility
- [ ] Physical Xbox-style controller test from title through all menus, shops, dialogue, battle and Bestiary.
- [ ] D-pad and left stick; dead zone; normalized diagonals.
- [ ] A confirm, B cancel, Start menu, LB/RB tabs.
- [ ] Disconnect/reconnect and changed device index.
- [ ] No stuck movement, double input, held-button skip or focus loss.
- [ ] Keyboard regression for arrows, Z/X, Enter/Space, I/Tab, Q/E.

## FIX-028 — Performance, presentation and room audit
- [ ] Inspect every built room for collision mismatch, tile seams, spawn overlap, camera bounds and exit markers.
- [ ] Check sprite/tileset registration, atlas dimensions and texture pages.
- [ ] Check supported window sizes/fullscreen, text clipping, font readability and transitions.
- [ ] Profile representative overworld, town, menu and four-member boss battle.
- [ ] Record frame rate, memory/resource warnings and any reproducible hitch.

---

# Stage 3 — Content and asset completion (P2/P3)

Content work begins only after the build is stable enough to test. Each chapter must have approved script, room(s), marker/spawn/exit data, dialogue, quest stages, encounter groups, enemy/boss data, rewards, art/audio, static audit and a manual playthrough.

## FIX-030 — Act V: The Fallen Knight (Chapters 12–14)
**Status: NOT STARTED as playable content; story approved**

- [ ] Build `rm_saltreach`, `rm_saltreach_pier`, `rm_flooded_ruins`, `rm_shipwreck`.
- [ ] Add all markers, spawns, exits and return paths.
- [ ] Implement approved Chapters 12–14 dialogue and story functions.
- [ ] Implement quest rows and persistent stage flags.
- [ ] Wire Drowned Coast encounters, Toll-Keeper, Saltreach Leviathan and Fallen Knight yielding encounter.
- [ ] Preserve the knight's approved anonymity, single fight, yielding outcome and no kill credit.
- [ ] Add water ambience, coast art, Bestiary updates and rewards.
- [ ] Play all three chapters end-to-end; no softlocks.

## FIX-031 — Act VI: Beneath the Mountains / Ironspine
**Status: NOT STARTED**

- [ ] Finalize owner-approved chapter scripts and unresolved lore.
- [ ] Build Ironspine mine/ruins rooms and valid overworld connections.
- [ ] Implement enemies, encounter tables, boss, quests, NPCs, merchants and rewards.
- [ ] Add dedicated environment tileset and required sprites/audio.
- [ ] Validate progression, equipment tier and party recruitment.
- [ ] Play through and record results.

## FIX-032 — Act VII: The Ashlands
**Status: PARTIAL blockout/content; act not complete**

- [ ] Preserve existing Ashlands breach/ruins/depths blockout and trader work.
- [ ] Finalize approved act story and chapter scripts.
- [ ] Complete dedicated Ashlands tileset and final room art.
- [ ] Implement story flags, dialogue, quests, encounters and boss progression.
- [ ] Test act gates, trader stock, return routes and level/balance curve.

## FIX-033 — Act VIII: The Truth / Frostwilds
**Status: PARTIAL; armoury room exists**

- [ ] Preserve `rm_rimehold` armoury and existing assets.
- [ ] Complete Frostwilds settlement and frozen ruins maps.
- [ ] Finalize act scripts, quests, NPCs, enemy groups, boss and rewards.
- [ ] Resolve remaining Aethari/Ash Veil/Crownveil lore only from approved canon.
- [ ] Complete final Bestiary entries, music, ambient audio and art.
- [ ] Test all gates and progression.

## FIX-034 — Finale: Alden Marr and the Ashen Crown
**Status: NOT STARTED**

- [ ] Preserve Alden's canon: starts as a liberator of serfs and rebuilder of Eldoria; ambition grows; after King Aldric IV falls he takes the capital and claims the throne; Kael and Taren must stop him.
- [ ] Preserve locked **Ending C — The Last Usurper**.
- [ ] Build Alden's overworld/battle sprite and portraits without replacing existing character assets.
- [ ] Implement the final dungeon, pre-battle scenes and party checks.
- [ ] Implement Alden's three distinct boss phases with phase thresholds, actions, visuals, dialogue and state transitions.
- [ ] Implement final scenes, ending sequence, credits/return behavior and save completion flag.
- [ ] Balance against the intended late-game party/gear; no automatic enemy level scaling.
- [ ] Play the entire finale from entry through ending; verify all flags and save/load after completion.

## FIX-035 — Art and animation inventory
- [ ] Replace only explicitly approved placeholders: Blackwood atlas, Ashlands tileset, coast tileset, and any confirmed missing enemy/NPC/party animations.
- [ ] Verify sprite dimensions, frame counts, origins, collision masks, import settings and generator/source provenance.
- [ ] Check missing status icons, portraits, battle poses, overworld walk sets and boss phase art against the current asset inventory.
- [ ] Never overwrite a working sprite or tileset without a backup and explicit approval.
- [ ] Update `docs/ASSET_INVENTORY.md` and import documentation.

## FIX-036 — Story bible and specification reconciliation
- [ ] Align exactly eight main acts in all story docs, roadmap, README and in-game chapter/act labels.
- [ ] Keep the four-person core (Kael Varyn, Taren, Lyra, Caelan) while retaining Sera and existing recruited/reserve content.
- [ ] Reconcile chapter vs act numbering without rewriting approved story.
- [ ] Reconcile Adventure menu Save/Load wording with save-crystal restriction.
- [ ] Verify hybrid encounter presentation and classic ordered formation are documented consistently.
- [ ] Preserve no-auto-level-scaling and classic progression.
- [ ] Update outdated README counts/status only from a fresh measured tree.
- [ ] Mark proposed, approved, implemented and runtime-verified story distinctly.

---

# Stage 4 — Release readiness (P3)

## FIX-040 — Full playthrough and regression gate
- [ ] Execute `docs/PLAYTEST_RUNBOOK.md` and every applicable case in `docs/TEST_PLAN.md`.
- [ ] Complete all built chapters in order on a fresh save.
- [ ] Complete a migrated-save regression.
- [ ] Complete a full four-active-member party regression.
- [ ] Complete controller regression.
- [ ] Complete audio and visual review.
- [ ] Re-run every static validator, chapter audit, equipment checker and unit/regression test.
- [ ] No P0/P1 failures, progression softlocks, save corruption or crashes remain.
- [ ] Attach evidence and record every NOT RUN case.

## FIX-041 — Desktop build and external playtest package
- [ ] Confirm supported desktop target(s) and export settings.
- [ ] Produce a clean Windows executable/data package from a verified commit.
- [ ] Test on a second machine/account where possible.
- [ ] Include controls, known issues, save location and feedback instructions.
- [ ] Verify assets/datafiles/audio are included and save path is writable.
- [ ] Archive the exact commit SHA and build artifact.

## FIX-042 — Release documentation and handoff
- [ ] Update README, changelog, roadmap, asset inventory, test evidence and AI backlog.
- [ ] Record licensing/provenance for third-party and generated assets.
- [ ] Record known issues and supported resolutions/controllers.
- [ ] Tag a version only after release gates pass.

---

# Immediate execution order

1. **FIX-001:** review PR #58, include it in the #55 integration candidate, and confirm the complete diff against main.
2. **FIX-002:** owner runs GameMaker IDE compile on the complete candidate; repair compiler errors only.
3. **FIX-003/004:** verify startup, title, display and intro in the same session.
4. **FIX-010/011/012:** reproduce and repair inventory selection, field item use and equipment interaction.
5. **FIX-020–028:** run system-by-system regression; fix every reproducible defect.
6. **FIX-030–036:** implement remaining approved content and assets one chapter/system at a time.
7. **FIX-040–042:** full playthrough, external executable and release packaging.

## Evidence required to close any fix

Every closed item must record:
- Commit/PR link and changed files.
- Exact reproduction steps (for bug fixes).
- Expected and actual result.
- Automated checks and outputs.
- GameMaker IDE/runtime version.
- Manual test result and screenshot/video/log where useful.
- Remaining limitations and follow-up tasks.

**Current hard blocker:** This coding/repository environment cannot perform the user's local GameMaker IDE GUI/runtime test. The owner must provide the compile and playtest results; no agent should claim these as passed without evidence.

**First implementation deliverable:** a clean, reviewable integration PR for the #52–#55 stabilization chain, followed by a GameMaker compile gate. No new gameplay feature work should jump ahead of this queue.
