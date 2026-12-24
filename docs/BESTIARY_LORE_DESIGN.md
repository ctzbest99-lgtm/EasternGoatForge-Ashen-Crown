# Bestiary Lore Design — ASHEN CROWN

**Status:** Design proposal for implementation; not yet runtime behavior  
**Scope:** Expand the existing Bestiary's narrative value without replacing its enemy database, combat logic, save data, or current interface.

## 1. Design goal

The Bestiary is a secondary narrative system. Every entry should contribute one useful piece of information about Eldoria, the Crown, the war, the Architects, the Ash, or the Crownveil. Entries should reward curiosity without becoming exposition dumps.

The player's understanding should accumulate across entries. A Bandit can reveal the consequences of Greyhaven's destruction; a Fallen Knight can expose the Crown's hidden history; an Ash-corrupted creature can suggest that the Ash is older and stranger than ordinary people understand.

**Writing rule:** one entry, one new idea. Do not explain an entire faction, historical event, or supernatural mystery in a single description.

## 2. Existing implementation to preserve

The current GameMaker project already has:
- 43 Bestiary IDs in `scr_bestiary_ids()`.
- Seen and defeated tracking in `scr_bestiary_mark_seen()` and `scr_bestiary_mark_defeated()`.
- Alias handling for enemy variants.
- Save integration for the existing Bestiary payload.
- Enemy stats and combat facts sourced from `scr_get_enemy_data()`.
- One-line lore from `scr_bestiary_desc()`, currently constrained to a 72-character description budget by `scr_bestiary_desc_fit()`.
- Sprite lookup and silhouette rendering for undiscovered entries.

Do not replace these systems or create a second enemy database. Keep combat values, drops, weaknesses, encounter tables, enemy IDs, and battle behavior unchanged as part of this lore task.

The current list contains **43 entries**, not 42. Keep the existing IDs and order unless a separate approved content change requires otherwise.

## 3. Canon and continuity guardrails

Use the repository's story bible, chapter scripts, and lore canon report as the authority. In particular:

- Eldoria is the central kingdom on Eldara.
- The Architects and Aethari are the same ancient civilization. “Architects” is the default term for Bestiary/UI text; “Aethari” is reserved for characters and records with deeper knowledge.
- The Crownveil is an ancient barrier built by the Architects. It is failing, and its core twist must remain protected: it was built to keep something in, not out.
- The Ash is a force not native to the world that corrupts creatures, people, and places. Its origin, purpose, and consciousness remain open questions.
- “Ash Veil” is not currently a defined canon term in the repository. Do not silently equate the Ash Veil with the Ash, Crownveil, Ashlands, or Ashen Crown. For current entries, use the established term “Ash” or “Ash-corrupted” unless the owner formally defines “Ash Veil.”
- The Fallen Knight is an office/type, not a confirmed individual identity. The approved Act V reveal is that the Crown has sent knights across the Crownveil for a century; those who returned are called Fallen Knights. Do not identify the recurring mysterious knight or connect him to Kael's family.
- The Crown is not uniformly evil. Show ordinary soldiers, corrupt officials, honorable people, and sincere believers where appropriate.
- Do not turn rumors, theories, or incomplete records into objective narration. Label them as rumors, disputed accounts, or damaged records.

When a planned entry would reveal a major mystery earlier than the story allows, gate its deeper note behind the relevant chapter/story flag. Do not reveal late-game truths in an Act I entry.

## 4. Recommended progression model

Use three short lore stages, but keep each stage compact and tied to player action:

| Stage | Trigger | Content |
|---|---|---|
| Encountered | First time the enemy appears in battle | A 1–2 sentence field description: what it is, where it is found, or what people believe about it. |
| Defeated | First credited defeat; respect yield behavior | One additional historical clue or behavioral observation. |
| Investigated | A deliberate story/world trigger, not simply repeated grinding | One deeper note from a document, location, NPC, quest flag, or chapter reveal. |

Implementation notes:
- “Investigated” must be an explicit event/flag. Do not unlock it merely because an enemy has been defeated many times.
- Use the existing seen/defeated values as the foundation. Add only the minimum state needed for the investigated stage.
- Preserve enemy alias behavior so level variants share the correct entry.
- A yielding enemy must not receive a death/defeat credit unless the existing story design explicitly grants it. The Fallen Knight Act V encounter yields and should follow its current rules.
- Store unlock state in the existing Bestiary save payload. Add a backward-compatible migration/default for old saves; old saves must load with existing discoveries intact.
- Never make Bestiary lore unlocks affect combat balance, enemy AI, rewards, or encounter rates.

## 5. Three example entries

These are proposed copy examples for the existing world. The Encountered lines intentionally fit the current short-description style. The deeper notes should only appear when their story gates have been reached.

### Entry: Bandit

**Category:** Humanoid / Outlaw  
**Known region:** Greyhaven Farmlands, Old Road, and the Abandoned Bandit Camp.

- **Encountered:** “Bandits came sniffing after the fires at Greyhaven.”
- **Defeated:** “Some still speak like soldiers. One begged he had stayed in the army.”
- **Investigated:** “The camp holds scavenged royal kit beside stolen farm tools. The road has made enemies of people who once served or lived under the Crown.”

**Lore purpose:** Connects the immediate aftermath of Greyhaven's destruction to the wider instability of the kingdom. The game script already establishes that bandits came after the fires and that the tutorial Bandit refers to having stayed in the army. Do not claim all bandits are starving victims, former soldiers, or members of one organized rebellion; those are not established facts.

### Entry: Fallen Knight

**Category:** Humanoid / Crownveil-returned  
**Known region:** Abandoned Bandit Camp and Old Watchtower; later appearances follow the story.

- **Encountered:** “A knight in old Crown plate, silent beneath a weathered helm.”
- **Defeated:** “The name describes an office, not one known man. The Crown's records are incomplete.”
- **Investigated:** “The Crown has sent knights across the Crownveil for a century. Those who returned were called Fallen Knights.”

**Lore purpose:** Turns a recurring enemy type into evidence of a long-running royal secret. Gate the investigated note until the approved Act V reveal so it does not spoil the mystery. Keep the identity of the recurring knight who recognizes Kael unresolved.

### Entry: Ashen Wretch

**Category:** Ash-corrupted / Unknown  
**Known region:** Use the enemy database and encounter data for the exact locations; do not invent a region.

- **Encountered:** “A body that will not lie still.”
- **Defeated:** “The Ash has changed the body, but its first shape is hard to forget.”
- **Investigated:** “Old records describe the Ash as something not native to this world. They disagree on what it wants.”

**Lore purpose:** Establishes the Ash as a corrupting force while protecting its origin and intent as mysteries. Do not call this creature an “Ash Veil creature” in shipped text until “Ash Veil” is defined and approved in the story bible.

## 6. Additional content rules

1. Keep the visible first description to approximately 72 characters while the current pane uses that limit.
2. Keep each additional note to one or two short sentences. Prefer concrete details over abstract lore.
3. Avoid repeating the same historical fact across several monsters. Entries may cross-reference one another, but each should add a different clue.
4. Use region, faction, and era details only when supported by the enemy database, chapter scripts, or story bible.
5. Boss entries may carry larger revelations, but they must obey chapter gates and canon.
6. Use uncertainty deliberately: “records disagree,” “villagers claim,” or “the Crown's account says” where the source is uncertain.
7. Do not add new factions, named historical figures, wars, dates, or supernatural rules solely to fill an entry.
8. Do not require players to complete the Bestiary to understand the main plot.

## 7. Suggested lore coverage across the existing roster

Use the 43 existing entries to distribute information instead of adding monsters just to carry lore.

- **Eldoria and ordinary life:** Bandits, Cutpurses, Dock Thugs, Debt Collectors, Debtman, Magistrate Vell.
- **The Crown and its institutions:** Crown Patrolmen, Crown Crossbowmen, Occupation Soldiers, Crown Sergeants, Garrison enemies, Crown Guard Elite, Blackguard, Commander Hailen.
- **The war and its aftermath:** Fallen Knight, Hollow Soldier, Grave Spider, Barrow Husk, Oath Iron, Grave Moth, Forgotten King.
- **The Architects:** Ward Sentinel, Glyph Wisp, Aethari Automaton, Sanctuary Warden, Door Warden, Door Warden Boss.
- **The Ash and corrupted nature:** Ash Wolf, Grey Ash Wolf, Ashen Wretch, Ashbound Hunter, Shade Stalker, Lost One, Briar Hulk, Burn-Line Hulk, Night Moth Swarm.
- **Regional history and local ecology:** Emberwake and the remaining region-specific creatures.

This is a coverage guide, not permission to invent unsupported history. Check every line against canon before shipping.

## 8. UI and interaction proposal

Keep the existing Bestiary layout and sprite plate. Add a compact lore-stage indicator to the detail pane:

- Encountered
- Defeated
- Investigated

Show only unlocked text. For locked stages, show a neutral hint such as “Further notes undiscovered”; do not display spoiler text. If the current detail pane cannot fit the additional note, use a simple page/tabs control within the Bestiary detail view rather than shrinking the existing combat stats until they become unreadable.

Keep the existing undiscovered silhouette behavior and encounter counter. The Bestiary should remain navigable with the project's existing keyboard/controller input conventions.

## 9. Implementation sequence

1. Audit all 43 current descriptions against the story bible, chapter scripts, enemy data, and lore canon report.
2. Build a lore matrix: enemy ID, canonical location, faction/category, lore topic, story gate, source document, and proposed text for each unlock stage.
3. Replace placeholder/location-only descriptions with concise, canon-supported copy. Keep the 72-character initial-description constraint unless the UI is deliberately updated.
4. Add investigated-state tracking using explicit story/world triggers.
5. Extend the existing save payload with backward-compatible defaults and migration tests.
6. Update the Bestiary detail pane to display unlocked stages without breaking existing stats, sprites, scrolling, or controls.
7. Test first encounter, first defeat, yield cases, alias variants, repeated encounters, old saves, new saves, save/load, and story-gated reveals.
8. Run the GameMaker project validation and manual IDE compile/playtest. Do not claim runtime success based only on static inspection.

## 10. Acceptance criteria

- [ ] All 43 existing entries have been audited; no entry is silently dropped or duplicated.
- [ ] Every entry adds at least one distinct, canon-supported worldbuilding detail.
- [ ] No entry contradicts the story bible or resolves an open mystery without approval.
- [ ] “Ash Veil” remains an unresolved naming decision until formally defined.
- [ ] The Fallen Knight's identity remains unresolved; the Act V office reveal is correctly gated.
- [ ] Encountered/defeated/investigated states unlock only from their intended triggers.
- [ ] Existing enemy IDs, combat stats, AI, drops, and encounter tables are unchanged.
- [ ] Existing save files load without losing Bestiary discoveries.
- [ ] New discoveries persist after save/load.
- [ ] Yielding encounters and enemy aliases retain their existing behavior.
- [ ] The Bestiary UI remains readable and controller/keyboard navigable.
- [ ] GameMaker validation, IDE compile, and manual playtest results are recorded separately.

## 11. Source-of-truth files checked

- `gamemaker/scripts/scr_bestiary/scr_bestiary.gml`
- `gamemaker/scripts/scr_enemy_database/scr_enemy_database.gml`
- `docs/story/STORY_BIBLE.md`
- `docs/story/LORE_QUESTIONS_AND_CANON.md`
- `docs/story/CHAPTER1_SCRIPT.md`

This document is a design and implementation specification. It does not claim that the new lore stages, UI, or save migration have been implemented.
