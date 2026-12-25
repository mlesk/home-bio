# The records, one by one

Written for the United States. The logic carries over elsewhere; see `places.md` for the local names.

## Contents

Deeds, Tax rolls, City directories, Census, Fire insurance maps, Building permits, Newspapers, Probate and court, Vital records and cemeteries, Photographs, Existing research

## Deeds

**Prove:** who bought and sold, when, which land, sometimes the price.
**Where:** county recorder, register of deeds or county clerk (in Louisiana the parish clerk; in Connecticut, Rhode Island and Vermont the town). Recent decades are often online. Older books may be on FamilySearch, whose Full-Text Search reads handwritten land and probate records with a free account.

How to chain:
1. Take the newest deed. Note seller (grantor), buyer (grantee), date, book and page, and the full legal description.
2. Look for a clause such as "being the same premises conveyed by". It names the deed before.
3. If there is none, look up the seller in the **grantee** index before that date, to find how they got the land.
4. Repeat back to the first subdivision, or the land grant.
5. Check each step by comparing legal descriptions. The same person may have owned several lots.

**Misleads:**
- "One dollar and other consideration" hides the price.
- A quitclaim may only clear a doubt about title, and may not be a sale.
- If a chain breaks, think of death (probate), marriage (a new surname), a sheriff's or tax sale, foreclosure, a trust or company, a deed recorded years late, or one never recorded.
- Lots are split and joined, so an old deed can cover far more than today's lot.
- Torrens or registered land is filed separately from ordinary deeds.

Mortgages show when money was raised, often to build. Subdivision plats and early deeds may hold restrictive covenants.

## Tax rolls

**Prove:** who was charged, and the value of land and buildings, often every year.
**Where:** county assessor, city archives, state archives.
A sudden rise in the building value is one of the best signs of construction or a large addition. The name may be an agent or a former owner.

## City directories

**Prove:** who lived or worked at an address, usually yearly, with jobs.
**Where:** public library, Internet Archive, HathiTrust, Ancestry, Fold3, state digital libraries.
From about the 1910s to the 1930s, depending on the city, many have a street section that lists residents by house number. Start there, then look up each name in the alphabetical section. Common marks: `h` or `r` for home, `bds` for boards, `wid` for widow of, `(c)` for a Black resident, a hostile practice that still helps to find people. The canvass was done months before printing. Wives, children, lodgers and servants are often missing.

## Census

**Proves:** a household on one day: names, ages, relations, birthplaces, work.

| Federal year | Useful for a house |
|---|---|
| 1790 to 1840 | Head of household only, others counted |
| 1850 to 1870 | Everyone free is named. No street address. 1850 and 1860 list enslaved people on separate schedules, mostly without names |
| 1880 | First to give street and number, in cities |
| 1890 | Nearly all lost after a 1921 fire |
| 1900, 1910 | Address, owned or rented, mortgaged or free |
| 1920 | The same, with year of immigration |
| 1930, 1940 | Home value or monthly rent. 1940 gives 1935 residence and income |
| 1950 | Newest open census, released April 1, 2022 |

Federal sheets are closed for 72 years, so 1960 should open in April 2032.

**Finding a house:** find its enumeration district, then read the sheets by street and number. Steve Morse's One-Step site has district finders, and the National Archives has the 1950 census and its district maps. Then check the neighbors against a directory, to be sure it is the right block. Before 1880, match the owner's name, the ward, and neighbors known from deeds or maps.

**State censuses** fill the years between. Which states took them, and which survive, varies: check a current list for the state. New York, Kansas, Iowa and New Jersey have useful runs. New York's 1855 census says how long each person had lived in the town.

**Misleads:** names are spelled by ear, ages drift, and the sheet records who was there that day or was reported to be.

## Fire insurance maps

**Prove:** footprint, stories, material and use of each building on the survey date.
**Where:** Library of Congress Sanborn collection (free, not complete, and maps still in copyright are not online), state and university libraries, and ProQuest's Digital Sanborn Maps through a library. Before Sanborn, look for Perris, Hopkins, Bromley and other city atlases.

Reading one: pink is brick, yellow is wood frame, blue is stone or concrete, gray is metal in many editions. Green, gray and brown stand for fireproof building or adobe in some editions, so check the key. `D` is a dwelling, `S` a store, `F` or `Apts` flats or apartments. A number gives the stories, `B` a basement. A dashed line at the front is an open porch. House numbers sit by the street, and sometimes old and new numbers appear together. Read the key on the volume's own first sheet, because the marks changed.

Compare every edition. The change between two editions dates an addition, a porch, a garage or a demolition to a span of years. Many volumes were updated with pasted slips, so check the "corrected to" date on the volume.

## Building permits

**Prove:** what work was proposed, when, by which owner, architect and builder, at what cost.
**Where:** city building department, city archives, sometimes a historical society. Ask for the whole file or permit card for the address, under every old number.
A permit is a plan. Look for the final inspection, a certificate of occupancy, a tax change or a map to show that the work was done. Water, sewer and gas connection records can be older than permits.

## Newspapers

**Prove:** little by themselves, and add the most life: sales, weddings, funerals from the house, fires, burglaries, room-to-let notices, parties, court cases.
**Where:** Chronicling America at the Library of Congress (free; its old site and API were replaced by loc.gov in 2025), state newspaper sites, Internet Archive, Fultonhistory, and by subscription Newspapers.com, GenealogyBank and NewspaperArchive, often free through a library.

`house.py queries` writes the search strings. Also try:
- the number with the street name alone ("227 Duffield"), without "Street", because column space was short;
- the old number in the years before renumbering;
- "residence of", "at the home of", "funeral from the residence", "to let", "for sale", next to the street name;
- a married woman under her husband's name ("Mrs. Thomas Truesdell");
- common scanning errors: `rn` for `m`, `f` for the old long `s`, `c` for `e`.

Read the page image, not only the machine text. Note paper, date, page and column. If the machine-readable site is used directly, stay under about 20 requests a minute.

## Probate and court

**Prove:** how a house passed at a death, who the heirs were, sometimes every object in every room.
**Where:** county probate or surrogate's court, FamilySearch. Look for wills, inventories, guardianships and partition suits. Divorce, foreclosure and debt cases can also describe a house.

## Vital records and cemeteries

Birth, marriage and death certificates (state or county, with privacy limits on recent ones), church registers, Find a Grave, obituaries. Death certificates give the place of death, which is often the house. An online family tree is a lead only.

## Photographs

Tax photographs (New York City about 1940 and in the 1980s, and other cities), historical society collections, aerial photographs, the families of former residents, real estate listings for recent changes. Date a photograph by cars, signs, wires and porches. A photograph published more than 95 years ago is out of copyright in the United States. An unpublished one may not have. Archives may also set terms of use.

## Existing research

Look for it early, because it can save weeks: National Register nominations, landmark and historic district reports, the Historic American Buildings Survey, state inventory forms, walking-tour notes, local history rooms. Follow the footnotes to the records.
