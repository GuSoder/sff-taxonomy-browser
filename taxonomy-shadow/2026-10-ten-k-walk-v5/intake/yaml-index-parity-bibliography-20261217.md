# YAML and browser index parity: sourced bibliography corrections, 2026-12-17

YAML-only. The live index and its existing cover files are unchanged. A legacy `included_titles` list is intentional catalog metadata. Where a record also has a partial `books` list, such as the existing opening title of Semiosis, keep the existing structured metadata and jacket rather than replacing it with the live view. The first ten corrections use the author or publisher's series list, not an unverified copy of the index. None of them creates a new work or shelf.

| Fiction | Titles now recorded in YAML | Sources |
| --- | --- | --- |
| The Books of Babel | Senlin Ascends; Arm of the Sphinx; The Hod King; The Fall of Babel | [1](https://www.hbgacademic.com/series/josiah-bancroft/the-books-of-babel/), [2](https://www.hachette.com.au/series/the-books-of-babel) |
| All Our Hidden Gifts | All Our Hidden Gifts; The Gifts That Bind Us; Every Gift a Curse | [1](https://www.candlewick.com/9781536225266/all-our-hidden-gifts/), [2](https://www.candlewick.com/9781536230291/the-gifts-that-bind-us/), [3](https://www.candlewick.com/9781536236149/every-gift-a-curse/) |
| Seven Devils | Seven Devils; Seven Mercies | [1](https://astrapublishinghouse.com/tax-series/seven-devils-g3a/) |
| Between Earth and Sky | Black Sun; Fevered Star; Mirrored Heavens | [1](https://www.simonandschuster.com/series/Between-Earth-and-Sky) |
| Rump | Rump: The (Fairly) True Tale of Rumpelstiltskin; Jack: The True Story of Jack and the Beanstalk; Red: The True Story of Red Riding Hood; Grump: The (Fairly) True Tale of Snow White and the Seven Dwarves | [1](https://www.lieslshurtliff.com/books) |
| Supernatural Minnesota | The Businessman: A Tale of Terror; The M.D.: A Horror Story; The Priest: A Gothic Romance; The Sub: A Study in Witchcraft | [1](https://www.isfdb.org/cgi-bin/pe.cgi?35641=), [2](https://sf-encyclopedia.com/entry/disch_thomas_m) |
| The Aegypt Cycle | Ægypt; Love & Sleep; Daemonomania; Endless Things | [1](https://johncrowleyauthor.com/magic-and-history/), [2](https://smallbeerpress.com/books/2007/05/01/endless-things/) |
| Semiosis | Semiosis; Interference; Usurpation | [1](https://torpublishinggroup.com/interference/?format=trade&isbn=9781250317810), [2](https://torpublishinggroup.com/usurpation/?format=hardback&isbn=9781250809162) |
| The Jasmine Throne | The Jasmine Throne; The Oleander Sword; The Lotus Empire | [1](https://www.hbglibrary.com/series/tasha-suri/the-burning-kingdoms/), [2](https://tashasuri.com/the-lotus-empire/) |
| 2001: A Space Odyssey | 2001: A Space Odyssey; 2010: Odyssey Two; 2061: Odyssey Three; 3001: The Final Odyssey | [1](https://www.penguinrandomhouse.com/series/C1D/space-odyssey-series/), [2](https://www.penguinrandomhouse.com/books/28148/3001-the-final-odyssey-by-arthur-c-clarke/) |

The Dark Is Rising Sequence: quote the comma in *Over Sea, Under Stone* so the entire title parses as one value. The new catalog link is the visually matched same Aladdin paperback jacket, not a different design; the original publication year and live art are unchanged. [Publisher title](https://www.simonandschuster.com/books/Over-Sea-Under-Stone/Susan-Cooper/The-Dark-Is-Rising-Sequence/9781665932905), [Aladdin edition](https://www.isfdb.org/cgi-bin/pl.cgi?229761=), [cover](https://covers.openlibrary.org/b/id/436197-L.jpg).

## Remaining visible differences, no change in this patch

* *Semiosis*: public has books 1 and 2; official Tor list confirms *Usurpation* as book 3. The YAML fix records all three. The public omission will need its own checked cover/display edit.
* *The Jasmine Throne*: public has books 1 and 2; Suri and Orbit confirm *The Lotus Empire* as book 3. The YAML fix records all three. The public omission will need its own checked cover/display edit.
* *The Aegypt Cycle*: author documents original *Ægypt*, later renamed *The Solitudes*. Public ASCII display is *Aegypt*; not an extra book or an edition to count twice.
* *Supernatural Minnesota*: four exact original library titles include subtitle lines. Public uses the same four novels under shortened titles. No extra books are inferred.
* *The Soulflake Conspiracies*: YAML identifies Miles Cameron's currently displayed single series novel as *Soulstealer*, [author's own series entry](https://christiancameronauthor.com/book/soulstealer/). Index uses the series name and no nested book. Same one book, no missing novel demonstrated.
* *Seven Realms*: YAML has the four core novels already. The public uses the series name only. [Publisher's opening title](https://www.simonandschuster.com/books/The-Demon-King/Cinda-Williams-Chima/A-Seven-Realms-Novel/9781423121362). The connected Shattered Realms merits separate shared-world scope checks before changing the public card.
* *The Heir Chronicles*: YAML has five original novels, [publisher series list](https://www.hbgacademic.com/series/cinda-williams-chima/the-heir-chronicles/). The public card has no nested book list.
* *Alex Craft*: YAML has seven original novels, [publisher series list](https://www.penguinrandomhouse.com/series/AI6/an-alex-craft-novel/). The public card has no nested book list.
* *Dante Valentine*: YAML lists all five separate novels, [author series list](https://www.lilithsaintcrow.com/the-books/dante-valentine/); public index lists only the first two. The omnibus is not a sixth novel.
* *Ringworld*: four public titles match the Ringworld subseries described by the [SFE](https://sf-encyclopedia.com/entry/niven_larry). YAML lacks that volume list, but the [author's bibliography](http://www.larryniven.net/?q=universes-of-larry-niven) explicitly binds it to a larger Known Space universe. Do not canonize the truncated boundary without auditing the wider current tree and crossovers.
* *Green Town*: public includes *Summer Morning, Summer Night*, a [publisher-confirmed collection](https://subterraneanpress.com/summer-morning-summer-night/). It omits *Something Wicked This Way Comes* despite the shared setting. [SFE's entry](https://sf-encyclopedia.com/entry/bradbury_ray) discusses the forms and connections. Do not copy this live list to canonical YAML; verify whether a past decision explicitly carved out collections or the linked novel before changing the browser.
