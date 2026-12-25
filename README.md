# home-bio

A Claude skill that researches a house and turns deeds, census sheets, fire insurance maps, permits and old newspapers into a sourced biography of the place and the people who lived there.

**[See a sample home bio](https://mlesk.github.io/home-bio/)**: 227 Duffield Street in Brooklyn, New York.

## What you get

- `report.html`: one self-contained web page. Pick a year to see who owned the house, who lived there and what the building looked like, then check the records behind each claim.
- `research/`: the same material as Markdown and CSV, including the chain of title, conflicts, open questions and a source register.

The skill does not fill gaps with guesses. Missing owners show as gaps, inferences are marked, and each source says whether the record itself was read or only cited by another work. Living people are left out of the report.

## Install

Zip the `house-biography` folder and upload it as a skill in Claude, or copy it into Claude Code:

```
git clone https://github.com/mlesk/home-bio.git
mkdir -p ~/.claude/skills
cp -r home-bio/house-biography ~/.claude/skills/
```

Then ask Claude something like "Research the history of my house at 12 Elm Street, Galena, Illinois."

## Rebuild the sample

The build script needs Python 3.8 or later and nothing else.

```
cp -r house-biography/assets/example /tmp/sample
python3 house-biography/scripts/house.py check /tmp/sample
python3 house-biography/scripts/house.py build /tmp/sample
cp /tmp/sample/report.html docs/index.html
```

## About the sample

The sample draws mainly on the New York City landmark report LP-2645 and one Brownstoner article. The original deeds and census sheets were not read for it, and the page marks them that way.

## Layout

| Path | Contents |
|---|---|
| `house-biography/` | The skill: instructions, reference guides, build script, page template, worked example and an evaluation case |
| `docs/` | The sample page, served by GitHub Pages |

If you run the skill on your own house, share only `report.html` and `research/`. `house.json` and `evidence/` can name living people.

## License

MIT, see [LICENSE](LICENSE). The bundled Besley and Libre Franklin fonts are separate, under the SIL Open Font License, in `house-biography/assets/fonts/OFL.txt`.
