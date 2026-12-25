---
name: house-biography
description: Research the history of a house or building and turn it into a sourced biography with an interactive web page. Use it whenever someone asks about the history of their home, who used to live at an address, when a house was built, a chain of title, old deeds, census records for an address, Sanborn or fire insurance maps, building permits or old newspaper stories about a house, or wants to organize a folder of house records, even if they do not say "house biography".
---

# House biography

Chain deeds, census sheets, fire insurance maps, permits, directories and newspapers into the story of everyone who lived in one house. The person ends up with a folder:

```
<house-slug>/
  house.json     every fact, with its sources (the only file you edit)
  evidence/      scans, photos and transcripts
  searches.md    ready-made search strings for this address and these people
  report.html    one self-contained page: year dial, story, people, chain of title, evidence
  research/      the same material as Markdown and CSV
```

`scripts/house.py` checks the facts and builds the outputs. It needs Python 3.8 or later and nothing else. `<skill>` below means the folder that holds this file.

## Two rules that decide whether the result is worth having

**Never fill a gap with a guess.** People will repeat this story to their families and to buyers. Record only what a source says, mark what you infer, and show what is missing. A house with half its owners traced and the rest marked as gaps is a good result. An invented owner, a made-up page number or a plausible newspaper item ruins all of it. If you cannot reach any records, say so and hand over a plan; do not write a story.

**Say how each record was read.** Set `seen` to `image` if you looked at the record, `transcript` if you read someone's text of it, and `cited` if another work only refers to it. A search result snippet is a lead, not a source: open the page before you cite it.

## Workflow

### 1. Start

Get the address, with city and state or country. Ask in one message what they already have (a deed, a title report, an abstract, old photos, family stories) and whether they own or live in the house. Start on public records without waiting for the answer.

```
python3 <skill>/scripts/house.py init <folder> --address "12 Elm Street" --place "Galena, Illinois"
```

Read `references/data-format.md` before you first edit `house.json`, and look things up in `assets/example/house.json` when the format is unclear. It is a full worked example, 227 Duffield Street in Brooklyn.

### 2. Pin down the parcel

Find the parcel number, the legal description (lot, block, subdivision) and every earlier address. Do this first: streets were renamed and renumbered, and a search under today's number can return a different house. The assessor's "year built" is often a round-number estimate, so treat it as a lead.

### 3. Work through the records

`references/records.md` explains each record type: what it proves, where it is, how to search it and how it misleads. `references/places.md` lists sources by country. Work in this order, because each step supplies names or dates for the next:

1. **Deeds, backward** from the present owner to the first. This gives names and dates.
2. **Directories and census, forward** from the first year. These show who lived there, often not the owner.
3. **Fire insurance maps and permits.** These show the building and how it changed.
4. **Newspapers**, searched by address and by each name from steps 1 and 2.
5. **Probate, vital records and cemeteries**, to close deed gaps and finish people's lives.

After steps 1 and 2, and again whenever new names appear, run `python3 <skill>/scripts/house.py queries <folder>` and work through `searches.md`.

Add facts to `house.json` as you find them, not at the end. Log each search in `search_log`, including those that found nothing or were blocked, so nobody repeats them and the gaps are honest. Search the web for the current home of a collection if a link fails, because these sites move.

### 4. When you cannot get at a record

Much of this sits behind sign-ins, paywalls, CAPTCHAs or a courthouse counter. Do not try to get around those. Do what you can reach, then give the person one short list, most useful first: the office or site, the exact book and page or search to run, what it should answer, and how to send it back (a phone photo is fine). Many public libraries give free access to paid genealogy and newspaper sites. When files come back, read each one, save it in `evidence/`, and carry on.

If the person asks you to use only what they give you, skip the searches, treat their notes as transcripts, and turn every search you would have done into a question with a next step.

### 5. Test the story against itself

Read `references/evidence.md`, then look at everything together:

- Does each owner's sale match the next owner's purchase? If not, add an entry with `link: "gap"`.
- Do ages, middle initials and jobs show that a person in two records is one person? Common names merge easily.
- Do the map, the permit and the census agree about the building in the same year?
- Where records disagree, add the versions to `conflicts` with a finding. Do not quietly pick one.

Put what is still unknown in `questions`, each with the next record to check.

### 6. Write the chapters

One chapter per household or era, usually three to seven. Cite every paragraph. Give servants, lodgers, tenants and children the same care as owners. Tell plainly what the records show about enslavement, exclusion, restrictive covenants, deaths and crime, without drama and without softening. The writing guide is in `references/evidence.md`.

### 7. Check, build and look

```
python3 <skill>/scripts/house.py check <folder>
python3 <skill>/scripts/house.py build <folder>
```

Fix every error. Fix each warning, or be able to say why it stands. `build --draft` gives a preview while facts are incomplete. Then look at the page. Add `#story`, `#ownership` or any other view name to its address, or `#y1935` to open a year. Without a browser window, a headless one works: `chromium --headless --window-size=1280,1600 --screenshot=out.png "file:///path/report.html#story"`.

### 8. Hand it over

Give the person `report.html` and the `research/` folder. In a few sentences, say what the house's story turned out to be, how much of its life has a known owner and a named resident (the Evidence view shows both), what is still inferred, and the one or two records most worth getting next. Tell them to share only `report.html` and `research/`, since `house.json` and `evidence/` can name living people. Later finds go into `house.json`, followed by another build.

## Living people

Leave living people out. The page is easy to forward, and it ties names to a home address. Set `living: true` on anyone alive or possibly alive, and write "A private owner" elsewhere. With no birth or death date, treat anyone who first appears in the last 90 years as possibly alive until a record shows otherwise. The build stops if a living person's name appears anywhere else. If the living person is the one asking, tell them that you left their name out and why, and add it if they say they want it (`living: false` with `deceased_basis: "Living, named at their own request"`). Do not gather other current residents' details, and if the request is really about finding or watching someone who lives there now, decline that part.
