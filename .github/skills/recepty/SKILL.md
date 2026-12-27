---
name: recepty
description: 'Manages recipes in the recipe repository as uniform Markdown files (ingredients as a checklist, numbered steps, notes) filed under a category with a generated index. Saves a recipe from a web page, refreshes a recipe from its web source, or adds a recipe typed in by hand without a URL. Keeps the user''s own notes separate and never touches them. Use when the user provides a recipe URL, pastes or dictates a recipe, or asks to add, save, rewrite, update, categorize or tidy a recipe, or to update the recipe index.'
---

# Saving recipes

The recipe files themselves are written in Czech. Only these instructions are in English.

## Recipe repository

This skill lives in the recipe repository itself (`.github/skills/recepty/`). The repository root is the workspace root; all paths below are relative to it. Recipes are stored in `kategorie/<category-slug>/`.

## Modes

| Situation | Where to look |
|---|---|
| The user gives a URL that is not in the repository yet | "Procedure" below |
| The user gives a URL that is already in the repository, or asks to refresh a recipe from the web | "Updating a recipe from the web" |
| The user gives a recipe without a URL (pasted, dictated, typed) or asks to tidy a hand-written file | "Manual recipes" |

A recipe without the `zdroj` field is a manual recipe.

## Procedure

1. Fetch the page from the given URL with a web-reading tool. If the page cannot be loaded, say so and save nothing.
2. Check for duplicates: `grep -rl "<url>" kategorie --include=*.md`. If the recipe already exists, do not overwrite it; follow "Updating a recipe from the web" if the user agrees.
3. Determine the category following "Choosing a category" below. Do not save anything until the category is settled.
4. Build the file from the template below, following "Fidelity to the source" strictly.
5. Save it as `kategorie/<category-slug>/<recipe-slug>.md`.
6. Run the build scripts from the repository root:
   - `python3 .github/skills/recepty/scripts/build_index.py .` regenerates the index in `README.md` (categories, alphabetical order, tags).
   - `python3 .github/skills/recepty/scripts/build_html.py .` regenerates the HTML website in `docs/` (one page per recipe with checkable ingredients, plus `index.html`). It also removes pages of deleted or moved recipes.

   Whenever these instructions say "run the build scripts", run both commands in this order.
7. Tell the user where the recipe was saved and under which category. Do not push or commit unless asked.

## Choosing a category

List existing categories from the subfolders of `kategorie/` (`ls -d kategorie/*/`). Read the exact name with diacritics (e.g. `Hlavní jídla`) from the `kategorie` field of any recipe in that folder. If the folder is empty, derive it from the slug.

1. **The user specified a category:**
   - Use it. If it matches an existing category (even without diacritics or in a different form), use the existing one.
   - If it does not exist, treat it as a request for a new category and create it without asking again.
2. **The user did not specify a category:** pick the best fit among existing categories and propose it to the user.
   - If the match is unambiguous, you may save the recipe and state in the reply where it went (the user can move it).
   - If you are unsure or several categories fit, ask and offer the 2 to 3 best existing categories.
3. **No existing category fits, or none exist:** ask the user whether to create a new one. Propose a concrete name, e.g. "Create a new category Polévky?". Do not create a new folder without confirmation.

When moving a recipe to another category, change `kategorie` in the frontmatter, move the file to the right folder in `kategorie/`, and run the build scripts again.

## File template

Keep the template, headings and all recipe content in Czech.

```markdown
---
nazev: "Svíčková na smetaně"
kategorie: "Hlavní jídla"
stitky: [hovězí, omáčka, knedlík]
porce: 4
cas: "2 h"
zdroj: "https://example.com/recept"
pridano: 2026-11-29
---

# Svíčková na smetaně

**Porce:** 4 · **Čas:** 2 h · **Zdroj:** [example.com](https://example.com/recept)

## Suroviny

### Maso
- [ ] 800 g hovězí svíčkové
- [ ] 1 ks cibule

### Omáčka
- [ ] 200 ml smetany

## Postup

1. První krok.
2. Druhý krok.

## Poznámky ze zdroje

- Tip ze zdroje.

## Moje poznámky

-
```

## Fidelity to the source

The saved recipe must match the web page exactly in content. Never improvise.

**Ingredients**
- The ingredient list contains only food and drink. Equipment and tools (baking dish, pan size, mixer, skewers, etc.) never go into `## Suroviny`, even if the source lists them there. Move them to `## Poznámky ze zdroje` in the source wording (e.g. "Zapékací miska cca 25 × 20 cm.").
- Keep every ingredient, its amount and its unit exactly as written. Do not change, round, convert (g to ml, cups to g, etc.), scale to other servings, merge, split or reorder ingredients.
- Do not add ingredients that the source does not list (not even salt, water or oil), and do not drop any, including optional ones.
- Keep the source's ingredient groups and the wording of alternatives (e.g. "ghee or half olive oil and half butter").
- Only formatting may change (e.g. `1x lžička` to `1 lžička`, correct Czech inflection of the unit). Amounts stay the same.
- If an amount is missing or unclear in the source, copy it as it is (e.g. "ovoce dle chuti") and do not guess. Mention it to the user.

**Steps**
- Keep every step in the original order and with the original meaning. Do not skip, merge, reorder or add steps, and do not add your own tips, reasoning or assumptions.
- Keep all concrete details: temperatures, times, amounts, equipment, doneness checks and warnings that are part of a step.
- You may drop only filler: greetings, personal anecdotes, repeated or purely decorative sentences, marketing, links to other pages and "see tips below" style remarks. A sentence that changes what the cook does must stay.
- If the source offers alternative methods, keep all of them in the source order.
- Steps written as steps stay in `## Postup`. Separate tips and notes from the page go to `## Poznámky ze zdroje`.

**Check before saving**
- Compare the number of ingredients and steps with the source and make sure nothing is missing or invented.
- In the reply, briefly list which sentences were omitted as filler, so the user can verify.

## Source notes and own notes

Every recipe file has up to two note sections with different owners:

- `## Poznámky ze zdroje`: tips and notes from the web page, plus equipment lines moved out of the ingredient list. It belongs to the skill and may be rewritten when the recipe is refreshed from the web. Omit the section if there is nothing to put in it. Manual recipes never have it.
- `## Moje poznámky`: the user's own notes, edited by hand only. It is always the last section of the file, with a single `-` as placeholder when empty.

Rules for `## Moje poznámky` (in every mode: new recipe, refresh, category move, tidying, index update):

- Treat everything from this heading to the next `## ` heading or the end of the file as the user's text and keep it byte for byte. Do not edit, reformat, translate, shorten, reorder, merge, delete or move it.
- Never add anything to it on your own initiative and never put source content there.
- The only exception is an explicit user request to change a specific note. Then change only what was asked.
- Never put the user's own notes into any other section.

## Updating a recipe from the web

Use this when a file with the same `zdroj` already exists and the user agrees to refresh it or asks for an update. Only recipes with `zdroj` can be refreshed.

1. Read the existing file first. If it has `## Poznámky` but no `## Moje poznámky` (old format), do not overwrite anything: ask the user which of those notes are their own, and wait for the answer.
2. Keep the whole `## Moje poznámky` section verbatim aside.
3. Fetch the page and build the recipe following "Fidelity to the source".
4. Replace `nazev`, `porce`, `cas`, the header line, `## Suroviny`, `## Postup` and `## Poznámky ze zdroje`. Keep `kategorie`, `stitky`, `pridano`, `zdroj` and the file name as they are, because the user may have edited them.
5. Put the saved `## Moje poznámky` back unchanged as the last section and check that it is identical to the original.
6. Run the build scripts and tell the user briefly which ingredients, steps or notes changed.

## Manual recipes

Use this when the user gives a recipe without a URL (pasted, dictated or typed text), or asks to tidy a recipe file that was written by hand.

- The file has the same format, tags, category choice, slug rules and index entry as a web recipe, with these differences: no `zdroj` field, no `**Zdroj:**` in the header line, and no `## Poznámky ze zdroje` section. Nothing is fetched and the recipe cannot be refreshed from the web; say so if the user asks.
- `pridano` is today's date. `nazev` is required, so ask if it is missing. Add `porce` and `cas` only if the user gave them. Propose 2 to 5 `stitky` from the content, as for web recipes. Choose the category following "Choosing a category".
- Fidelity applies to the user's text: keep ingredients, amounts, units and steps as given. Do not add, correct, improve or reorder anything. If something is unclear, ask or keep it as written. Keep the user's wording and do not translate unless asked. Equipment lines are not ingredients: put them in `## Moje poznámky`.
- Notes or tips the user wrote together with the recipe go into `## Moje poznámky` verbatim. Without any, leave the `-` placeholder.
- Tidying a hand-written file: add missing frontmatter fields, fix the section headings to match the template, keep all content, and run the build scripts. `nazev` and `kategorie` are required. Do not touch `## Moje poznámky`.
- Editing an existing manual recipe: change only what the user asked for, then run the build scripts.

## Rules

- Required frontmatter fields are `nazev` and `kategorie`, plus `zdroj` for recipes from the web (a recipe without `zdroj` is a manual recipe). Quote values that contain a colon.
- `stitky` are 2 to 5 short lowercase words (main ingredient, dish type, diet such as `bezlepkové` or `vegetariánské`).
- If the recipe has a single ingredient group, omit the `###` subheadings. If it has several (dough, filling, glaze), use one subheading per group.
- Each ingredient is an item `- [ ] amount ingredient`. Follow "Fidelity to the source" above.
- Steps are a numbered list, one step per item. Follow "Fidelity to the source" above. If the recipe has several parts, do not restart numbering; keep the original order.
- Copy only ingredients, steps, servings and time. Omit intro stories, ads, comments and photos.
- If the source is in another language, translate it into Czech faithfully, without changing meaning, amounts or units.
- Put tips and notes that are present in the source into `## Poznámky ze zdroje`, together with equipment lines moved out of the ingredient list. Do not invent any. If there is nothing to add, omit the section.
- Every file ends with `## Moje poznámky`. See "Source notes and own notes".
- The file name (slug) is lowercase, without diacritics, words separated by hyphens: `svickova-na-smetane.md`. The same applies to the category folder: `kategorie/hlavni-jidla/`.
- Do not sort files within a category folder manually; alphabetical order comes from the index in `README.md`, which is generated by the script, never by hand.
- Never edit files in `docs/` by hand. The `.md` files are the single source of truth; the website is regenerated from them by `build_html.py`. Its look lives in `.github/skills/recepty/assets/` (`style.css`, `recept.js`).

## Repository structure

```
recepty/
├── README.md              # intro + auto-generated index
├── docs/                  # generated HTML website (GitHub Pages), never edit by hand
└── kategorie/             # the recipes (source of truth), one folder per category
    ├── dezerty/
    │   └── tvarohovy-kolac.md
    ├── hlavni-jidla/
    │   └── svickova-na-smetane.md
    └── snacky/
```

## Searching

- By name: `README.md` (index) or `ls kategorie/<category>/`.
- By tag or ingredient: `grep -ril "tvaroh" kategorie --include=*.md`.
