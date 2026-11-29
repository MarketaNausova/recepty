---
name: recepty
description: 'Saves a recipe from a web page into the recipe repository as a uniform Markdown file (ingredients as a checklist, numbered steps, source link, notes) and files it under a category. Use when the user provides a recipe URL, or asks to add, save, rewrite or categorize a recipe, or to update the recipe index.'
---

# Saving recipes

The recipe files themselves are written in Czech. Only these instructions are in English.

## Recipe repository

This skill lives in the recipe repository itself (`.github/skills/recepty/`). The repository root is the workspace root; all paths below are relative to it.

## Procedure

1. Fetch the page from the given URL with a web-reading tool. If the page cannot be loaded, say so and save nothing.
2. Check for duplicates: `grep -rl "<url>" . --include=*.md`. If the recipe already exists, ask whether to overwrite it.
3. Determine the category following "Choosing a category" below. Do not save anything until the category is settled.
4. Build the file from the template below, following "Fidelity to the source" strictly.
5. Save it as `<category-slug>/<recipe-slug>.md`.
6. Run `python3 .github/skills/recepty/scripts/build_index.py .` from the repository root, which regenerates the index in `README.md` (categories, alphabetical order, tags).
7. Tell the user where the recipe was saved and under which category. Do not push or commit unless asked.

## Choosing a category

List existing categories from the folders in the repository (`ls -d */`, ignoring hidden folders). Read the exact name with diacritics (e.g. `Hlavní jídla`) from the `kategorie` field of any recipe in that folder. If the folder is empty, derive it from the slug.

1. **The user specified a category:**
   - Use it. If it matches an existing category (even without diacritics or in a different form), use the existing one.
   - If it does not exist, treat it as a request for a new category and create it without asking again.
2. **The user did not specify a category:** pick the best fit among existing categories and propose it to the user.
   - If the match is unambiguous, you may save the recipe and state in the reply where it went (the user can move it).
   - If you are unsure or several categories fit, ask and offer the 2 to 3 best existing categories.
3. **No existing category fits, or none exist:** ask the user whether to create a new one. Propose a concrete name, e.g. "Create a new category Polévky?". Do not create a new folder without confirmation.

When moving a recipe to another category, change `kategorie` in the frontmatter, move the file to the right folder, and run the index script again.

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

## Poznámky

-
```

## Fidelity to the source

The saved recipe must match the web page exactly in content. Never improvise.

**Ingredients**
- The ingredient list contains only food and drink. Equipment and tools (baking dish, pan size, mixer, skewers, etc.) never go into `## Suroviny`, even if the source lists them there. Move them to `## Poznámky` in the source wording (e.g. "Zapékací miska cca 25 × 20 cm.").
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
- Steps written as steps stay in `## Postup`. Separate tips and notes from the page go to `## Poznámky`.

**Check before saving**
- Compare the number of ingredients and steps with the source and make sure nothing is missing or invented.
- In the reply, briefly list which sentences were omitted as filler, so the user can verify.

## Rules

- Required frontmatter fields are `nazev`, `kategorie` and `zdroj`. Quote values that contain a colon.
- `stitky` are 2 to 5 short lowercase words (main ingredient, dish type, diet such as `bezlepkové` or `vegetariánské`).
- If the recipe has a single ingredient group, omit the `###` subheadings. If it has several (dough, filling, glaze), use one subheading per group.
- Each ingredient is an item `- [ ] amount ingredient`. Follow "Fidelity to the source" above.
- Steps are a numbered list, one step per item. Follow "Fidelity to the source" above. If the recipe has several parts, do not restart numbering; keep the original order.
- Copy only ingredients, steps, servings and time. Omit intro stories, ads, comments and photos.
- If the source is in another language, translate it into Czech faithfully, without changing meaning, amounts or units.
- Put tips and notes that are present in the source into `## Poznámky`, together with equipment lines moved out of the ingredient list. Do not invent any. If there is nothing to add, leave the section empty (a single `-`).
- The file name (slug) is lowercase, without diacritics, words separated by hyphens: `svickova-na-smetane.md`. The same applies to the category folder: `hlavni-jidla/`.
- Do not sort files within a category folder manually; alphabetical order comes from the index in `README.md`, which is generated by the script, never by hand.

## Repository structure

```
recepty/
├── README.md              # intro + auto-generated index
├── dezerty/
│   └── tvarohovy-kolac.md
├── hlavni-jidla/
│   └── svickova-na-smetane.md
└── snacky/
```

## Searching

- By name: `README.md` (index) or `ls <category>/`.
- By tag or ingredient: `grep -ril "tvaroh" . --include=*.md`.
