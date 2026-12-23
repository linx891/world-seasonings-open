# World Seasonings Atlas — Open Reference Index

Browse and search a preliminary multilingual index of culinary seasonings, condiments and aroma research terms. Open **index.html** locally in any modern browser, or use the CSV/TSV files. No account, API, installation, or network request is required for search. Source links open their publishers' sites only when selected.

**[Join the taste experience / 参加世界有味体验 ↗](https://docs.google.com/forms/d/e/1FAIpQLSfqucsAD3dV92aTcaudxv0_KgDhCkYiVe2AF527GUcfUaZEuA/viewform)** · Adults only, voluntary anonymous feedback / 成年人自愿匿名反馈 · External Google Forms / 外部表单 · No identifying details requested / 不要求提供身份信息.

**三类记录 / Three record classes**

<!-- BEGIN DATA COUNTS -->
| Dataset | Rows | Meaning |
|---|---:|---|
| FoodOn review queue | 890 | Imported ontology candidates, including 683 leaf terms; groups overlap. Not 890 unique spices. |
| Reference-only index | 339 | 302 culinary and 37 aroma-research name/region/source references; no article text or product formulations. |
| ChEBI identity references | 22 | Chemical identifiers and identity notes only; not ingredient approval or sensory measurements. |
<!-- END DATA COUNTS -->

Search with English or existing Chinese names; Chinese category terms and a bilingual query vocabulary also resolve to English equivalents. Common region names (e.g. Yunnan / 云南, China / 中国, India / 印度, Sri Lanka / 斯里兰卡) search only explicit region fields, not inferred origins or ingredient-name substrings. Combine region and ingredient terms with a space (e.g. 云南 pepper). Many FoodOn/ChEBI entries have only English names. Select a record class or category to narrow results. Coverage is preliminary and incomplete; entries reflect source-associated locations, not proof of production origin or country-wide coverage. Named broad regions are not treated as individual countries. One conservation-sensitive source record was excluded from the public reference index; it is not a material recommendation.

## Reuse, attribution and boundaries

- **`foodon_review_queue.csv`**, and its embedded subset in **`index.html`**: based on [FoodOn](https://github.com/FoodOntology/foodon), release 2026-09-20 (see `import_manifest.json`). FoodOn contributors, **CC BY 4.0** ([license](https://creativecommons.org/licenses/by/4.0/), local copy `LICENSE-FoodOn.txt`). Changes: selected ontology concepts, flattened labels, synonym and group fields, and added review status. No endorsement or exclusivity claimed.
- **`compound_reference_20261223_0630.tsv`**, and its embedded subset: chemical names and identifiers sourced from [ChEBI, EMBL-EBI](https://www.ebi.ac.uk/chebi/about), **CC BY 4.0** as recorded in the source rows. Attribution applies to the imported identity data; independently written notes are not ChEBI assessments. This is a selection of identity references, not a full ChEBI export. 
- **`reference_index.tsv`**, and its embedded subset: `REFERENCE_ONLY`. Each row lists an independently indexed name, region (when known) and a link. Third-party source contents are **not** relicensed, copied or commercially cleared by the index. Follow the source's terms for access and reuse; no license to linked content is granted. Traditional/community knowledge remains attributable to its holders.
- The original code in `build_index.py`, `verify.py`, and `merge_references.py`, and original search/interface portions of `index.template.html` and `index.html` is offered under MIT terms (see `LICENSE-Code.txt`); this **does not** relicense embedded FoodOn, ChEBI or linked reference data.
- No proprietary formulations, blending ratios or process steps. No claim that a name is food-grade, legally usable, safe for ingestion or topical application, or effective for health. No measured taste/odor claims, dosing or recipes. A source association is not evidence of permission, safety or sensory performance.

The expansion adds 92 reference-only culinary rows to the 247-row initial reference snapshot. The reference count is 339, not a count of unique species. Local variants, prepared seasonings, and separate regional product identities can share underlying botanical materials.

To merge additional verified reference-only TSV files into this index, then rebuild and check locally (Python 3 standard library; Node.js for JS checks): 

```sh
python3 merge_references.py /path/to/verified_candidates.tsv  # optional
python3 build_index.py
python3 verify.py  # published snapshot checks; update expected regression counts for later expansions
```

中文：这是全球调味品与香气研究的公开参考索引，并非完整香料名录、配方库或可食用安全名录。名称互译和分类需要继续人工核验；来源网页的权利仍属原作者，引用不是商业授权。
