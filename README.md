# 明清朝贡记录 / Ming–Qing Tribute Records

[中文](#中文) · [English](#english) · [年度计数 / Annual counts](results/annual_counts.csv) · [变点结果 / Change points](results/model_summary.csv) · [图 1–7 / Figures 1–7](results/figures/)

## 中文

本仓库配套论文 *Ming–Qing Tributary Relations Under Incomplete Historical Records: Event Intensity Estimation and Structural Change-Point Analysis*。主表保存了 1369–1891 年间的 **1,851 条朝贡记录**。按论文的朝代、组别和时间窗口筛选后，**1,553 条进入主分析，形成 11 条年度序列**。下载后即可查看原文、年度数据和模型结果，也可以从固定底本重新运行整套分析。

### 从史料到 1,851 条记录

1. **底本。** 主体材料取自《明实录》《清实录》的电子转录。GitHub 底本固定在 `garychowcmu/daizhigev20` 的 `4a6d6f2088825f132521d848c2ea86cf9c9a7620` 提交。《清太宗文皇帝实录》另用中文维基文库 65 个固定修订页面，每页保存题名、修订号和全文。补查材料包括《崇祯实录》《清太祖武皇帝实录》及太祖实录康熙本的转录快照。27 份书目或版本快照均附 SHA-256 和逐书覆盖表。[固定底本目录](https://github.com/garychowcmu/daizhigev20/tree/4a6d6f2088825f132521d848c2ea86cf9c9a7620/史藏/别史) · [维基文库修订快照](tribute_program/program/sources/qing_taizong_pages.json) · [逐书覆盖](tribute_program/output/source_coverage.csv)
2. **检索与审读。** 程序按卷、纪年和原文标记分段，将国名及其异写与“贡、貢、献、獻、进”等动作交叉检索。每个候选段落都有保存的纳入或排除决定，涉及进贡主体、物品、是否实收、纪年和使团归并。3,442 个候选中，1,720 段用于生成事件，1,722 段未单独入表。同一段可谈及多国，一条记录也可关联多段原文。[候选与判定理由](tribute_program/output/candidate_audit.csv) · [逐段判定](tribute_program/program/data/decisions.json) · [归并依据](tribute_program/output/merge_audit.json)
3. **导出。** 原始 CSV 共九列，明代 1,416 条，清代 435 条，保留 61 个原始国名标签。84 条列有至少一项数量资料或明确标注的合计，其余 1,767 条数量均记为“未载”。年份沿用实录纪年对应的公元年。多条证据并列时，题名、卷号和链接按相同顺序排列。[原始 CSV](data/tribute_data.csv) · [原始建库笔记](docs/tribute_database_notes.md)

| 原始列名 | English | 含义 / Meaning |
|---|---|---|
| 年份 | Year | 实录纪年对应的公元年 / CE year assigned from the annal chronology |
| 王朝 | Dynasty | 电子底本所属系列 / Dynastic source series |
| 朝贡国 | Polity label | 保留史料标签与异名 / Source label, including variants |
| 物品 | Goods | 品目、数量和单位。“未载”表示引文没有可归属的数量 / Items and attributable quantities, where recorded |
| 来源题名 | Source title | 引文所属实录或版本 / Annal or edition cited |
| 卷号 | Volume | 与题名相对应的卷次 / Volume for each source title |
| 史料原文 | Source passage | 保留字形与换行 / Quoted transcription, including embedded newlines |
| 转录来源 | Transcription provider | 电子转录的提供方 / Provider of the digital transcription |
| 来源连接 | Source link | 原表列名，链接指向固定提交或修订 / Original column spelling, with fixed-version links |

### 从原始行到年度计数

`y_t` 是某朝代、某组在年份 `t` 内纳入的 CSV 记录数。明代取 1369–1626 年，涉及朝鲜半岛（高丽、朝鲜）、琉球、暹罗、越南（安南、越南）、占城、爪哇和日本。清代取 1644–1891 年，涉及前四组。琉球包括原表的中山、山南、山北及一条“琉球（山东，原文）”，原标签可逐行追溯。

共排除 298 条，其中 261 条属于七组之外，36 条早于清代分析窗口，1 条是 1871 年清日记录。每个窗口内逐年补齐，得到明代 7 × 258 和清代 4 × 248，共 **2,798 个组别年度观测**。零表示该组该年在样本中没有记录。逐年史料覆盖尚未核实，`coverage_verified` 均为 `False`。一条记录可只记使团的一段行程，因此该指标衡量记录出现的频率。[逐行去留与原标签](results/row_audit.csv) · [年度计数](results/annual_counts.csv) · [分组样本数](results/sample_summary.csv)

年度表还给出三种核查口径。`source_groups` 对同组同年去除空白后完全相同的原文只计一次。`short_text_rows` 只计原文不超过 3,000 个字符的行。`annual_presence` 为有记录记 1、无记录记 0。跨年记载在主分析中保留各自年份。附录 B 表 B1 的 27 条引文可按逻辑 CSV 行号查找，表头为第 1 行，单元格内换行不另计行号。[附录 B1 原文](results/targeted_passages_B1.csv)

### 运行与复现

在仓库根目录打开终端。完整运行已在 **Python 3.12.14、NumPy 2.3.5、SciPy 1.17.0、Matplotlib 3.10.8** 上验证。首次安装依赖通常需要联网，之后可离线运行。单独重建原始 CSV 仅需 Python 3.10 或以上版本的标准库。

<details open>
<summary>macOS / Linux</summary>

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python reproduce.py
```

</details>

<details open>
<summary>Windows PowerShell</summary>

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproduce.py
```

</details>

运行后，`build/database/tribute_data.cvs` 是离线重建的九列主表，`build/rescan/comparison.json` 是从原文复扫后的候选 ID 比对，`build/analysis/` 是本次生成的统计表和图。原程序使用 `.cvs` 扩展名，该文件与 `data/tribute_data.csv` 字节相同。仓库中的 `results/` 保存了交付时的一次完整运行。以下命令使用已安装相应依赖的 Python。

```bash
python reproduce.py --database-only --out build/db-only
python reproduce.py --core-only --out build/core
python reproduce.py
```

三条命令依次为只重建数据库、核对表 1–3 和图 3 的数值、完整统计运行。如需从史料原文重新检索候选段落，请先按原目录结构将底本文件恢复到本地的 `tribute_program/raw/`，再运行 `python reproduce.py --rescan`。入口会先解开并核验乾隆朝的大文本。若需单独运行原程序，先执行一次 `--database-only`，再按原建库笔记操作。

### 核对结果与论文的对应

| 核对内容 | 本次实跑 |
|---|---|
| 原表、原程序导出、离线重建 | 三份文件 SHA-256 相同，也与论文附录 A 相同。`bf21d65e10bfee17e40b52ac4c1c0674747295b7e1f27934e88dfaa1faad8122` |
| 底本与候选 | 27 份快照哈希通过，复扫找回全部 3,442 个候选 ID，新增及遗漏均为 0。[底本校验](results/database_verification.json) · [复扫比对](results/rescan_comparison.json) |
| 表 1–3 与图 3 | 11 组的样本统计、所选变点数与年份、后验概率，以及表 3 的分段率和区间，共 204 项逐值核对均通过。概率和区间按论文显示精度核对。 |
| 表 6 与图 5 | 按论文种子重做四组、每组 120 次模拟。检出数依次为 0、120、120、11，与论文一致。两种下降情形各有 110/120 次在设定边界前后 10 年内检出。 |
| 表 4–5、附录 A1 与图 1–7 | 重新进行后验抽样并绘图。历史锚点及有序变点区间并列保存论文值与重算值。A1 的 27 个区间中有 7 个两端完全相同，其余区间有抽样差异。 |

模型在每段内采用恒定泊松率，率先验为形状–率参数化的 Gamma(0.5, 1)。每段至少 20 年，最多 4 个变点，变点数的先验为均值 1 的截断泊松分布。给定变点数时所有合法切法等概率。程序用动态规划对切法求和，先选后验最可能的变点数，再在该变点数下选后验最优切法。变点年份是新段第一年。例如，清代暹罗序列选出 **1781、1854**。清代越南序列选出 **0 个变点**。[模型结果](results/model_summary.csv) · [分段率](results/segments.csv) · [逐项核对](results/paper_checks.csv)

`tribute_program/` 保留随数据提供的建库程序及审读材料。根目录的 `reproduce.py` 和 `analysis/` 是依据论文第 3、4 节与附录 A 编写的统计复现实现。附件未含论文写作时的统计代码、内部研究方案或 Typst 排版工程。每组重新抽样 3,000 次，历史锚点先验每朝代抽样 15,000 次。敏感性分析包括 121 个常规拟合和 11 个变点上限为 6 的拟合。短窗口保留原起年，清代按论文截到 1850 年。论文未给出明代短窗的确切端点，本仓库示例取 1369–1600 年，可用 `--ming-short-end` 指定结束年。主分析始终使用完整窗口。[锚点比较](results/historical_anchors.csv) · [条件日期区间](results/date_intervals_A1.csv) · [敏感性分析](results/sensitivity.csv) · [模拟汇总](results/simulation_summary.csv)

### 上传到 GitHub

解压后，把含 `README.md` 的目录作为仓库根目录。网页上传时上传目录里的文件和文件夹，可先上传 `tribute_program/`，再上传其余内容，包括 `.gitattributes` 和 `.gitignore`。乾隆朝文本以 gzip 保存以便网页上传，运行时自动恢复原文件和哈希。`.gitattributes` 会保护 CSV、底本及审读文件的原始换行。[GitHub 文件上传说明](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)

## English

This repository accompanies *Ming–Qing Tributary Relations Under Incomplete Historical Records: Event Intensity Estimation and Structural Change-Point Analysis*. The source table contains **1,851 records** dated 1369–1891. The study uses **1,553 records in 11 annual series**. The archived outputs can be read directly, and the workflow can be run offline once the statistical dependencies have been installed.

### From the annals to the source table

1. **Texts and versions.** The principal source is the digitized Ming and Qing *Veritable Records* in `garychowcmu/daizhigev20`, fixed at commit `4a6d6f2088825f132521d848c2ea86cf9c9a7620`. The Qing Taizong annals use 65 fixed Chinese Wikisource revisions with titles, revision IDs and transcribed text. Supplementary checks cover the Chongzhen annals, the Wuhuangdi version of the Qing Taizu annals and an archived Kangxi recension of the Taizu text. The inventory covers 27 title/version snapshots, and the coverage table reports recognized volumes, gaps, candidate and cited row counts, and hashes. Volume coverage refers to these electronic texts. [Pinned source directory](https://github.com/garychowcmu/daizhigev20/tree/4a6d6f2088825f132521d848c2ea86cf9c9a7620/史藏/别史) · [Wikisource snapshots](tribute_program/program/sources/qing_taizong_pages.json) · [Coverage by source](tribute_program/output/source_coverage.csv)
2. **Discovery and review.** The scanner segments the text by volume, reign chronology and passage markers, then searches for historical polity names and tribute or presentation verbs. Archived editorial decisions record the sender, direction of transfer, receipt, goods, quantities, dates and links across passages. Of 3,442 candidate passages, 1,720 contribute to events and 1,722 are excluded as separate entries. A passage can name multiple polities, and multiple passages can support one record. [Candidate audit](tribute_program/output/candidate_audit.csv) · [Editorial decisions](tribute_program/program/data/decisions.json) · [Merge audit](tribute_program/output/merge_audit.json)
3. **Export.** The nine-column CSV contains 1,416 Ming and 435 Qing records with 61 original polity labels. At least one quantity or shared total is recorded in 84 rows. All quantities are unspecified in 1,767 rows. Year assignments follow the annal chronology. Source titles, volumes and fixed-version links align in order when a row cites more than one passage. The bilingual field dictionary appears under the Chinese section. [Source CSV](data/tribute_data.csv) · [Original database notes, in Chinese](docs/tribute_database_notes.md)

### From records to annual counts

The primary outcome `y_t` counts included rows for one dynasty, group and calendar year. The Ming window spans 1369–1626 for Korea (Goryeo and Joseon), Ryukyu, Siam, Vietnam (Annam and Vietnam), Champa, Java and Japan. The Qing window spans 1644–1891 for the first four groups. The Ryukyu group retains the original Zhongshan, Shannan and Shanbei labels and the unusual `琉球（山东，原文）` label. The audit preserves each original label and row ID.

Of the 298 exclusions, 261 belong to other polities, 36 predate the Qing window, and one is the 1871 Qing–Japan entry. The main sample contains 1,189 Ming and 364 Qing records. Reindexing every group to its full calendar gives 7 × 258 + 4 × 248 = **2,798 group-years**. A zero denotes the absence of an extracted row for that group and year. Annual coverage remains unverified throughout, and separate notices can concern the same embassy. [Row audit](results/row_audit.csv) · [Annual counts](results/annual_counts.csv) · [Sample summary](results/sample_summary.csv)

In the annual table, `source_groups` collapses identical whitespace-normalized passages within a group and year. `short_text_rows` counts rows whose source text has at most 3,000 characters. `annual_presence` indicates whether any row occurs. The 27 passages discussed in Appendix B retain their original logical CSV row numbers, with the header counted as row 1. [Appendix B1 passages](results/targeted_passages_B1.csv)

### Reproduce the results

Run the commands below from the repository root. The tested environment was Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. In a Python 3.12 virtual environment, run the following. The macOS/Linux and PowerShell blocks above also show how to create and invoke that environment.

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

The second command restores the large compressed Qianlong text, validates the source files, rebuilds the CSV, independently rescans candidate passages, fits all series, runs the simulations and generates seven figures. It writes the rebuilt CSV to `build/database/tribute_data.cvs`, the candidate comparison to `build/rescan/comparison.json` and statistical results to `build/analysis/`. The historical `.cvs` export and the supplied `.csv` are byte-identical. The `results/` directory contains one verified run.

For the database alone, `python reproduce.py --database-only --out build/db-only` needs only the Python 3.10+ standard library. For the main numerical tables and the probabilities in Figure 3, use `python reproduce.py --core-only --out build/core`. Running `python reproduce.py` performs the full statistical analysis from the frozen editorial decisions. To rerun the search for candidate passages in the historical texts, first restore the source files under `tribute_program/raw/` using their original directory structure, then run `python reproduce.py --rescan`. Before invoking individual scripts from the original database notes, run the database-only command once to restore the Qianlong snapshot.

### What was verified

| Manuscript item | Result of the packaged run |
|---|---|
| Source CSV | Supplied file, original export and rebuilt export match byte for byte and match Appendix A SHA-256 `bf21d65e10bfee17e40b52ac4c1c0674747295b7e1f27934e88dfaa1faad8122`. |
| Source and candidate audit | All 27 snapshot hashes match. The independent rescan recovers all 3,442 candidate IDs, with zero additions or omissions. [Database verification](results/database_verification.json) · [Candidate comparison](results/rescan_comparison.json) |
| Tables 1–3 and Figure 3 | All 204 comparisons pass at the printed precision, including the counts and selected change years for every series and all ten segment summaries in Table 3. |
| Table 6 and Figure 5 | Detection counts across four sets of 120 simulated series are 0, 120, 120 and 11, matching the manuscript. Both decline scenarios locate a change within ten years of the simulated boundary in 110/120 replications. |
| Tables 4–5, Appendix A1 and Figures 1–7 | Posterior draws and figure layouts are regenerated. Output files include both published and recalculated anchor probabilities and ordered date intervals. Seven of the 27 date intervals match at both endpoints. The remaining intervals differ under resampling. |

The primary model uses independent Gamma(0.5, 1) shape–rate priors on segment intensities, a 20-year minimum segment, and a Poisson(1) prior truncated at four changes. Admissible partitions are equiprobable conditional on the number of changes. Dynamic programming sums over partitions. The reported partition maximizes the conditional posterior for the posterior-modal change count, with each change dated to the first year of the new segment. Qing Siam selects 1781 and 1854, while Qing Vietnam selects zero changes. [Model summaries](results/model_summary.csv) · [Segment rates](results/segments.csv) · [Checks against printed values](results/paper_checks.csv)

The supplied database-generation code and editorial archives are retained under `tribute_program/`. The root entry point and `analysis/` implement the statistical methods described in Sections 3–4 and Appendix A. The supplied files did not include the authors’ original statistical scripts, internal protocol or Typst project. The analysis draws 3,000 posterior samples per series and 15,000 prior partitions per dynasty. Sensitivity outputs cover 121 regular fits and 11 further fits allowing six changes. The shorter windows keep the original starting years. The paper gives 1850 as the Qing end year and leaves the exact Ming bounds unspecified. The packaged example uses 1369–1600 for Ming and accepts `--ming-short-end` to change that choice. All main fits use the full windows. [Anchor comparisons](results/historical_anchors.csv) · [Conditional date intervals](results/date_intervals_A1.csv) · [Sensitivity results](results/sensitivity.csv) · [Simulation summary](results/simulation_summary.csv)

### Repository layout / 仓库目录

| Path | 中文 | English |
|---|---|---|
| [data/](data/) | 原始分析输入，保留 UTF-8 BOM 和原始字节 | Supplied analytical input with original BOM and bytes |
| [tribute_program/](tribute_program/) | 原建库程序、底本、冻结审读决定和原导出 | Source-building code, transcripts, frozen decisions and original exports |
| [docs/tribute_database_notes.md](docs/tribute_database_notes.md) | 随原数据提供的中文建库说明 | Original Chinese database notes |
| [reproduce.py](reproduce.py) · [analysis/](analysis/) | 统一运行入口及统计复现代码 | Entry point and statistical implementation |
| [reference/](reference/) | 抄录自论文的比对数值与历史锚点 | Printed benchmarks and historical anchors for comparison |
| [results/](results/) | 已实跑的表格、图和验证结果 | Verified outputs and figures |
| `build/` | 本地重新运行后生成 | Local outputs created when rerunning the workflow |

To upload, extract the ZIP and use the directory containing `README.md` as the repository root. With the GitHub web uploader, add `tribute_program/` in one batch and the remaining files and directories in another, including `.gitattributes` and `.gitignore`. The large Qianlong text ships as gzip and returns to its original byte content on first run. The attributes file preserves the bytes of the CSV and the archived sources across Git checkouts. [GitHub upload instructions](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
