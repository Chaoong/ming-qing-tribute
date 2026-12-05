# Ming–Qing Tribute Records

Replication materials for *Ming–Qing Tributary Relations Under Incomplete Historical Records: Event Intensity Estimation and Structural Change-Point Analysis*. The source table contains **1,851 records from 1369 to 1891**. Applying the paper’s polity groups and observation windows yields **1,553 records across 11 annual series**.

[Source data](data/tribute_data.csv) · [Annual counts](results/annual_counts.csv) · [Change-point estimates](results/model_summary.csv) · [Figures 1–7](results/figures/)

## From historical texts to event records

The project examined 27 electronic texts and editions. Most are transcriptions of the Ming and Qing *Veritable Records* from a fixed Daizhige repository revision. The Qing Taizong text uses 65 fixed Chinese Wikisource revisions. The English catalogue identifies each edition, links to its text and explains its role in the database. [Electronic source catalogue](electronic-sources.en.md) · [Coverage by source](tribute_program/output/source_coverage.csv)

![Workflow from source texts through passage screening and mission grouping to database export](tribute-corpus-workflow.png)

The scanner locates passages in which a historical polity name or spelling variant occurs alongside a tribute term. AI-assisted review checks who sent the goods, whether the court received them and which goods the passage identifies. Of 3,442 candidates, 1,720 passages supplied event records. The other 1,722 have recorded exclusion decisions and can still supply supporting evidence. [Candidate audit](tribute_program/output/candidate_audit.csv) · [Passage decisions](tribute_program/program/data/decisions.json)

### How passages become missions

One passage can describe multiple missions, and one mission can appear in several passages. Splitting the accepted passages by mission produced 1,904 event nodes. The program then applied 53 recorded merges using union–find, yielding 1,851 rows. The links between passages are editorial judgments. An offline rebuild replays those judgments. The decision tree summarizes how to evaluate the textual evidence when reviewing a link. [Recorded merge decisions](tribute_program/program/data/merges.json) · [Applied merges](tribute_program/output/merge_audit.json)

![Decision tree for assessing whether two passages describe the same tribute mission](tribute-mission-decision-tree.en.png)

### Reading the source CSV

The table contains 1,416 Ming and 435 Qing records and preserves 61 original polity labels. At least one quantity or shared total appears in 84 rows. In the other 1,767 rows, the sources give no attributable quantity. The CSV retains its original Chinese headers. The fields below follow their order in the file. [Download the source CSV](data/tribute_data.csv)

| Column | Original Chinese header | Field | Meaning |
| ---: | --- | --- | --- |
| 1 | 年份 | Year | CE year assigned from the annal chronology. |
| 2 | 王朝 | Dynasty | Dynastic series supplying the record. |
| 3 | 朝贡国 | Polity | Source label for the sending polity, including historical variants. |
| 4 | 物品 | Goods | Items presented, with quantities and units where recorded. |
| 5 | 来源题名 | Source title | Annal or edition containing each cited passage. |
| 6 | 卷号 | Volume | Volume corresponding to each source title. |
| 7 | 史料原文 | Source passage | Transcribed evidence, preserving original characters and embedded line breaks. |
| 8 | 转录来源 | Transcription provider | Collection that supplied the electronic text. |
| 9 | 来源连接 | Source link | Fixed-version link for each passage, in the same order as titles and volumes. |

## From records to annual counts

The primary outcome `y_t` counts included rows for one dynasty, group and calendar year. The Ming window spans 1369–1626 for Korea (Goryeo and Joseon), Ryukyu, Siam, Vietnam (Annam and Vietnam), Champa, Java and Japan. The Qing window spans 1644–1891 for the first four groups. The Ryukyu group retains the original Zhongshan, Shannan and Shanbei labels and one entry transcribed as Ryukyu (Shandong). The audit preserves each original label and row ID.

Of the 298 exclusions, 261 belong to other polities, 36 predate the Qing window, and one is the 1871 Qing–Japan entry. The main sample contains 1,189 Ming and 364 Qing records. Reindexing every group to its full calendar gives 7 × 258 + 4 × 248 = **2,798 group-years**. A zero denotes the absence of an extracted row for that group and year. Annual coverage remains unverified throughout, and separate notices can concern the same embassy. [Row audit](results/row_audit.csv) · [Annual counts](results/annual_counts.csv) · [Sample summary](results/sample_summary.csv)

In the annual table, `source_groups` collapses identical whitespace-normalized passages within a group and year. `short_text_rows` counts rows whose source text has at most 3,000 characters. `annual_presence` indicates whether any row occurs. The 27 passages discussed in Appendix B retain their original logical CSV row numbers, with the header counted as row 1. [Appendix B1 passages](results/targeted_passages_B1.csv)

## Files and directories on main

| Path | Role |
| --- | --- |
| [README.md](README.md) | Project overview, field guide and reproduction instructions. |
| [LICENSE](LICENSE) | License terms for the repository. |
| [data/](data/) | Published nine-column CSV used as input to the statistical analysis. |
| [tribute_program/](tribute_program/) | Database-building scripts, source snapshots, saved review decisions and original exports. |
| [analysis/](analysis/) | Python modules for annual series, change-point estimation, simulations, figures and benchmark checks. |
| [reference/](reference/) | Values transcribed from the paper and historical anchors used for comparison. |
| [results/](results/) | Archived annual counts, model estimates, audits, verification reports and seven figures. |
| [docs/](docs/) | Original database-construction notes (in Chinese). |
| [reproduce.py](reproduce.py) | Command-line entry point for rebuilding the database and rerunning the analysis. |
| [requirements.txt](requirements.txt) | Python dependencies for the statistical analysis and figures. |
| [electronic-sources.en.md](electronic-sources.en.md) | English catalogue of editions, source links and uses. |
| [tribute-corpus-workflow.png](tribute-corpus-workflow.png) | Diagram of the text-to-database workflow. |
| [tribute-mission-decision-tree.en.png](tribute-mission-decision-tree.en.png) | Decision tree for reviewing proposed mission merges. |

## Run and reproduce

Run the following commands from the repository root. The archived run used Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Once the dependencies are installed, the workflow runs offline.

**macOS / Linux**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python reproduce.py --rescan
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproduce.py --rescan
```

The full run restores the compressed Qianlong text, verifies the snapshots, rebuilds the CSV and runs the statistical analysis. Adding `--rescan` also repeats candidate discovery and compares the resulting IDs with the archived review set.

| To reproduce | Command (using the environment’s Python) | Output |
| --- | --- | --- |
| Database only | `python reproduce.py --database-only --out build/db-only` | Rebuilt source table and verification. Requires only the Python 3.10+ standard library. |
| Main numerical checks | `python reproduce.py --core-only --out build/core` | Tables 1–3 and the numerical values for Figure 3. |
| Full analysis | `python reproduce.py` | Rebuilt database, statistical tables, simulations and figures under `build/`. |
| Full analysis with independent rescan | `python reproduce.py --rescan` | Also writes `build/rescan/comparison.json`. |

The default rebuild writes `build/database/tribute_data.cvs`. The historical filename ends in `.cvs`; its contents are byte-identical to `data/tribute_data.csv`. Statistical outputs go to `build/analysis/`. To run the original database scripts individually, first run the database-only command to restore the Qianlong snapshot.

## What was verified

| Manuscript item | Result of the packaged run |
|---|---|
| Source CSV | Supplied file, original export and rebuilt export match byte for byte and match Appendix A SHA-256 `bf21d65e10bfee17e40b52ac4c1c0674747295b7e1f27934e88dfaa1faad8122`. |
| Source and candidate audit | All 27 snapshot hashes match. The independent rescan recovers all 3,442 candidate IDs, with zero additions or omissions. [Database verification](results/database_verification.json) · [Candidate comparison](results/rescan_comparison.json) |
| Tables 1–3 and Figure 3 | All 204 comparisons pass at the printed precision, including the counts and selected change years for every series and all ten segment summaries in Table 3. |
| Table 6 and Figure 5 | Detection counts across four sets of 120 simulated series are 0, 120, 120 and 11, matching the manuscript. Both decline scenarios locate a change within ten years of the simulated boundary in 110/120 replications. |
| Tables 4–5, Appendix A1 and Figures 1–7 | Posterior draws and figure layouts are regenerated. Output files include both published and recalculated anchor probabilities and ordered date intervals. Seven of the 27 date intervals match at both endpoints. The remaining intervals differ under resampling. |

The primary model uses independent Gamma(0.5, 1) shape–rate priors on segment intensities, a 20-year minimum segment, and a Poisson(1) prior truncated at four changes. Admissible partitions are equiprobable conditional on the number of changes. Dynamic programming sums over partitions. The reported partition maximizes the conditional posterior for the posterior-modal change count, with each change dated to the first year of the new segment. Qing Siam selects 1781 and 1854, while Qing Vietnam selects zero changes. [Model summaries](results/model_summary.csv) · [Segment rates](results/segments.csv) · [Checks against printed values](results/paper_checks.csv)

The supplied database-generation code and editorial archives are retained under `tribute_program/`. The root entry point and `analysis/` implement the statistical methods described in Sections 3–4 and Appendix A. The supplied files did not include the authors’ original statistical scripts, internal protocol or Typst project. The analysis draws 3,000 posterior samples per series and 15,000 prior partitions per dynasty. Sensitivity outputs cover 121 regular fits and 11 further fits allowing six changes. The shorter windows keep the original starting years. The paper gives 1850 as the Qing end year and leaves the exact Ming bounds unspecified. The packaged example uses 1369–1600 for Ming and accepts `--ming-short-end` to change that choice. All main fits use the full windows. [Anchor comparisons](results/historical_anchors.csv) · [Conditional date intervals](results/date_intervals_A1.csv) · [Sensitivity results](results/sensitivity.csv) · [Simulation summary](results/simulation_summary.csv)
