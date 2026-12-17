# YAML and browser index parity: mechanical corrections, 2026-12-17

These repairs do not change `index.html`, any live placement, fiction membership in the browser, genre definition, or hierarchy. The same displayed 3,465 fictions and 8,880 books remain live. Legacy `included_titles` is bona fide bibliography; filename alternates are not automatically wrong. This pass leaves ambiguous and bibliographic differences for source checks rather than copying the published index over YAML.

| Fiction | YAML-only correction |
| --- | --- |
| The Warden | Moved a dated placement note out of books into placement_history; preserved all real titles and the original note. |
| The Prospero's Children trilogy | Moved a dated placement note out of books into placement_history; preserved all real titles and the original note. |
| The Sixth World | Moved a dated placement note out of books into placement_history; preserved all real titles and the original note. |
| Dragaera | Removed residual reference in contract-assassins; live and canonical YAML already agree on arcane-trickster-heroes. |
| Night Angel | Removed residual reference in contract-assassins; live and canonical YAML already agree on arcane-trickster-heroes. |
| The Realm of the Elderlings | Removed residual reference in sworn-assassins; live and canonical YAML already agree on arcane-trickster-heroes. |
| The Fallen Blade series | Removed residual reference in sworn-assassins; live and canonical YAML already agree on arcane-trickster-heroes. |
| Old Man's War | Removed residual reference in super-space-soldier; live and canonical YAML already agree on star-alliance-chronicles. |
| The Private Memoirs and Confessions of a Justified Sinner | Removed residual reference in satanic-torment; live and canonical YAML already agree on rococo-fantasy. |
| Shadow Magic (Joshua Khan) | Restored missing genre YAML reference in necromancer; the work was already live in that same leaf. |
| Witch & Wizard | Restored missing genre YAML reference in outlaw-fantasy; the work was already live in that same leaf. |
| The Hollow King | Restored missing genre YAML reference in crown-outlaw-romantasy; the work was already live in that same leaf. |
| The Lost Queen | Restored missing genre YAML reference in royal-enemies-romantasy; the work was already live in that same leaf. |
| The Sad Tale of the Brothers Grossbart | Restored missing genre YAML reference in medieval-spiritual; the work was already live in that same leaf. |
| The Anomaly Quartet | Restored missing genre YAML reference in unmoored-selves; the work was already live in that same leaf. |
| The Memory War | Restored missing genre YAML reference in wreck-delving; the work was already live in that same leaf. |
| Thousand Cultures | Restored missing genre YAML reference in post-scarcity-politics; the work was already live in that same leaf. |
| The Hot War | Restored missing genre YAML reference in alt-cold-war; the work was already live in that same leaf. |
| Morris Baker | Restored missing genre YAML reference in alt-cold-war; the work was already live in that same leaf. |
| Awakened | Restored missing genre YAML reference in cryptid-horror; the work was already live in that same leaf. |
| Pearl | Restored missing genre YAML reference in creature-feature; the work was already live in that same leaf. |

Deferred: the truncated title Over Sea, Under Stone parses as two YAML keys. Renaming it changes the cover guard identity and would reintroduce a legacy local jacket. Confirm and inspect an exact external jacket before repairing that title. Publisher title authority: https://www.simonandschuster.com/books/Over-Sea-Under-Stone/Susan-Cooper/The-Dark-Is-Rising-Sequence/9781665932905
