# house.json

`init` creates the file. `assets/example/house.json` is a complete example. Leave out any optional field that you do not have.

## Contents

Shared rules, house, sources, people, ownership, building, households, events, chapters, conflicts, questions, search_log

## Shared rules

**Dates** are strings: `1851-06-05`, `1851-06`, `1851`, `~1851` (about), `<1829` (by), `>1916` (after). Keep the precision the record gives.

The year dial and the percentages use the plain year and ignore `~`, `<` and `>`. So end a tenure or a stay at the last date you can prove, and do not write a late `<` date that would make the page claim years nobody has shown.

**Ids** use letters, digits, `-` and `_`, and are unique across the file. Source ids are `S1`, `S2` and so on.

**confidence** is one of:

| Value | Use it when |
|---|---|
| `documented` | A record says it directly |
| `probable` | Several clues agree and nothing contradicts them |
| `possible` | One indirect clue |
| `unverified` | A story or claim with no record behind it |

**Text fields** (`text`, `bio`, `note`, `summary`, `why`, `claim`, `finding`) accept `[S1]` or `[S1,S4]` to cite, `[[person-id]]` or `[[person-id|other words]]` to link a person, `*italic*`, `**bold**`, a blank line between paragraphs, and `> ` for a quotation. Titles and names are plain text.

**Required fields.** `check` reports anything missing.

| Section | Must have |
|---|---|
| house | address, place, as_of |
| sources | id, type, citation, seen (and cited_in when seen is `cited`) |
| people | id, name, sources |
| stays | from, role, confidence, sources |
| ownership | id, owners, from, link, sources, confidence. A gap needs no confidence, and may have sources |
| building, households, chapters | id, from (or date for households), title, and sources (chapters cite inside the text) |
| events | id, date, category, title, confidence, sources |

## house

`name`, `address`, `place` ("City, State"), `tagline` (one line), `built` (a date), `built_text` ("about 1848 to 1851"), `parcel`, `legal_description`, `summary`, `as_of` (the end of the year dial: today if the house still stands, or an earlier date if you stopped there), `open_on` (the year the page opens on; by default the year with most people), `notice` (a banner, for a draft or an example), `former_addresses`: list of `{address, from, to, note, sources}`.

## sources

```json
{"id": "S4", "type": "deed", "title": "Deed to Harriet L. Truesdell, 1851", "date": "1851-06-05",
 "citation": "Kings County Office of the Register, Index to Deeds, Liber 248, page 403.",
 "repository": "Kings County Office of the Register", "url": "https://...", "accessed": "2026-01-15",
 "seen": "cited", "cited_in": "S1", "notes": "Cited in endnote 39."}
```

- `type`: deed, census, map, permit, newspaper, directory, tax, probate, vital, photo, report, book, oral, other.
- `seen`: `image`, `transcript` or `cited`. Notes that the person typed or copied by hand are `transcript`, even if they saw the original, and so is a described map. A story told to you is type `oral`, seen `transcript`. Make one source for each record in the notes, not one for the whole file. With `cited`, `cited_in` names the source that refers to it.
- `citation` must let a stranger find the record again.
- `transcript`: the words that matter, exactly as written, spelling included.
- `image`: a path inside the folder, such as `evidence/deed-1851.jpg` (JPG, PNG, WebP or GIF, about 1600 px wide). It is embedded in the page. Add `rights` (why it may be reproduced) and `alt`. If you are not sure of the rights, link to it with `url` instead.

## people

```json
{"id": "elizabeth", "name": "Elizabeth Harris", "aka": [], "role": "Servant", "born": "~1836",
 "birthplace": "North Carolina", "died": null, "occupation": "Servant", "bio": "... [S5]",
 "relations": [{"type": "sister of", "to": "other-id"}],
 "stays": [{"from": "1855", "to": "1855", "role": "Servant", "confidence": "documented",
            "sources": ["S5"], "note": "Not in the household by 1860."}],
 "sources": ["S5"]}
```

- `stays` are the times when records place the person in the house. A single census gives a stay from that year to that year; do not stretch it to the next one. If a person appears in two records years apart, write one `documented` stay for each record, and a `probable` stay for the years between if nothing suggests that they left. An owner with no sign of living there has `"stays": []`.
- With no `to`, the person is shown only in the `from` year. Use `"open": true` for a stay that lasts to `as_of`.
- `living: true` leaves the person out of the report. `deceased_basis` explains why someone with no death date is not living.

## ownership

Oldest first, with no holes. Each entry's `to` meets the next entry's `from`.

```json
{"id": "o5", "owners": ["Harriet L. Truesdell"], "short": "Harriet Truesdell", "people": ["harriet"],
 "from": "1851-06-05", "to": "1862-06-29", "link": "proven", "confidence": "documented",
 "grantor": "Robert G. and Mary A. Bonnell", "instrument": "Deed", "reference": "Liber 248, page 403",
 "price": "$2,400", "note": "...", "sources": ["S4"]}
```

- `link` says how this owner joins the one before: `proven` (a transfer from the last owner to this one, with a `reference`), `inferred` (say from what in `note`), or `gap` (nobody traced; use `"owners": ["Not traced"]` and no confidence).
- Heirs who sell after a death get an entry of their own from the death to the sale (`"owners": ["Heirs of Augusta Reinholt"]`, `inferred`, with the later deed as source).
- Call a living owner `"A private owner"`.
- `not_living: true` marks a recent owner that is a company, a public body or someone who has died.

## building

One entry per stage of the building: `{id, from, to, when, title, text, sources, plan}`. `when` replaces the printed dates. The optional `plan` draws a sketch in the colors of fire insurance maps:

```json
"plan": {"lot": {"w": 25, "h": 100}, "street": "Duffield Street",
  "neighbours": [{"x": -25, "y": 48, "w": 25, "h": 36, "label": "225"}],
  "shapes": [{"x": 0, "y": 48, "w": 25, "h": 36, "material": "brick", "label": "3 stories"},
             {"x": 0, "y": 84, "w": 25, "h": 8, "material": "frame", "open": true, "label": "Porch"}]}
```

Units are feet if you know them. The street runs along the bottom edge, so larger `y` is nearer the street. `material`: brick, frame, stone, concrete, metal, adobe, unknown. `open` is for porches. Draw only parts that a map, permit or description mentions. Rough proportions are fine when no sizes are given, because the page labels every plan as a sketch.

If a change is known only to fall between two maps, start the new stage at the later map's year, which is the first proof of it, and put the span in `when` ("Between 1896 and 1924"). If nothing is known after some year, end the last sketch there and add a stage titled "Not yet researched" without a plan.

## households

A list of people as one record gives them: `{id, date, title, members, note, sources}`. Members: `{person, name, relation, age, birthplace, occupation, note}`, where `person` is an id if they are in `people`, and `age` is a number.

## events

`{id, date, category, title, text, people, confidence, sources}`. `category`: people, ownership, building, news, neighborhood.

## chapters

`{id, title, from, to, see, text}`. `see` is the year that the chapter's button opens in the House view.

## conflicts

`{question, versions: [{claim, sources}], finding}`. At least two versions. `finding` says which one the report uses, and why. A legend about the house goes here too: one version is the story and who tells it, and the other is what the records do or do not show.

## questions

`{question, why, next_step}`. `next_step` names the record and the office or site.

## search_log

`{date, where, query, result, note}`. `result`: found, nothing, blocked, or not searched. Leave `date` out if you do not know it.
