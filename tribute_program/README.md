# Ming–Qing Tribute Database: File Guide

This directory contains the programs and review materials used to compile 1,851 tribute records dated 1369–1891. For analysis, use the [published CSV](../data/tribute_data.csv). For editions and fixed source links, see the [English source catalogue](../electronic-sources.en.md). A full rescan requires the source snapshots at the paths listed in the inventory.

| Path | Purpose |
| --- | --- |
| [README.md](README.md) | Directory guide to the programs and evidence behind the 1,851 published tribute records. |
| [output/](output/) | Exported database, passage and merge audits, and verification reports. |
| [program/](program/) | Python scripts for passage discovery, editorial review, database assembly and verification, plus the JavaScript exporter. |
| [output/tribute_data.cvs](output/tribute_data.cvs) | Original nine-column database export, with one row per reconstructed mission. The historical `.cvs` filename contains standard CSV data. |
| [output/events.json](output/events.json) | Connects each exported row to its event ID, constituent passages, merged nodes and structured goods. |
| [output/candidate_audit.csv](output/candidate_audit.csv) | Lists the decision and reason for each of the 3,442 candidates, with its text and source link. |
| [output/merge_audit.json](output/merge_audit.json) | Records the links actually applied during assembly, distinguishing merged mission nodes from passages attached as evidence. |
| [output/country_labels.csv](output/country_labels.csv) | Lists the polity labels used in the database. |
| [output/source_coverage.csv](output/source_coverage.csv) | Reports recognized volumes, gaps, candidate counts, cited rows and the snapshot hash for each source. |
| [output/previous_supplement_dispositions.csv](output/previous_supplement_dispositions.csv) | Traces how supplementary entries from the earlier dataset were handled during review. |
| [output/outside_body_keyword_checks.json](output/outside_body_keyword_checks.json) | Documents checks of keyword hits outside recognized body-text sections. |
| [output/identical_rows.json](output/identical_rows.json) | Lists groups of identical nine-field rows found during assembly. The published run found none. |
| [output/statistics.json](output/statistics.json) | Summarizes candidate decisions, event counts, date range, dynasties and quantity coverage. |
| [output/verification.json](output/verification.json) | Reports checks on the exported rows, source snapshots and CSV checksum. |
| [output/rescan_verification.json](output/rescan_verification.json) | Compares candidate IDs rediscovered by a fresh scan with the frozen review set. |
| [program/data/](program/data/) | Frozen candidate lists, editorial decisions, merge instructions and source inventories used by the scripts. |
| [program/sources/](program/sources/) | Earlier candidate indexes, source metadata and the fixed Wikisource text used by the parsers. |
| [program/rebuild.py](program/rebuild.py) | Offline entry point that rebuilds the database from saved decisions and verifies the result against the source snapshots. |
| [program/rescan.py](program/rescan.py) | Runs the scanners in an isolated copy and compares the newly discovered candidate IDs with the archived decisions. |
| [program/download_sources.py](program/download_sources.py) | Retrieves pinned GitHub texts and fixed Qing Taizong revisions. The archived Qing Taizu Kangxi transcription must be supplied separately. |
| [program/scan.py](program/scan.py) | Runs the main text and Wikisource parsers, reconciles their results with earlier candidates and retains stable passage IDs. |
| [program/legacy_parser.py](program/legacy_parser.py) | Parses volume and date headings, splits entries, matches polity names and tribute terms, and records source line numbers. |
| [program/legacy_wiki_parser.py](program/legacy_wiki_parser.py) | Extracts Qing Taizong candidates from Wikisource pages and records the revision link for each passage. |
| [program/residual_scan.py](program/residual_scan.py) | Repeats discovery with additional polity names and presentation verbs, retaining newly found candidates. |
| [program/supplemental_scan.py](program/supplemental_scan.py) | Searches four supplementary texts for tribute terms and handles the distinctive entry separators in the Chongzhen annals. |
| [program/review_tools.py](program/review_tools.py) | Loads candidates and earlier item-level data for side-by-side passage review. |
| [program/queue_view.py](program/queue_view.py) | Displays an indexed range of review candidates with excerpts around polity names. |
| [program/focus_view.py](program/focus_view.py) | Displays excerpts around references to tribute goods for closer review. |
| [program/curation.py](program/curation.py) | Defines inclusion, exclusion, item and merge operations and records the initial editorial decisions. |
| [program/new_curation.py](program/new_curation.py) | Adds decisions for further candidates, including mission splits, exclusions and links between passages. |
| [program/final_curation.py](program/final_curation.py) | Applies corrections to dates and goods and resolves specific mission identities. |
| [program/residual_curation.py](program/residual_curation.py) | Adds decisions and merge instructions for the supplementary candidates found by the expanded search. |
| [program/build_database.py](program/build_database.py) | Builds mission nodes, applies saved links using union–find, consolidates goods and evidence, and writes the database and audits. |
| [program/build_csv.mjs](program/build_csv.mjs) | Passes the prepared rows through a workbook and serializes the resulting cells as CSV. |
| [program/verify.py](program/verify.py) | Checks candidate decision coverage, row contents, evidence alignment, duplicate rows and source-file hashes. |
| [program/data/candidates.json](program/data/candidates.json) | Final indexed set of 3,442 candidate passages, including source text, normalized text, dates and locations. |
| [program/data/decisions.json](program/data/decisions.json) | Inclusion or exclusion decision for each candidate, with reasons, mission details and field corrections. |
| [program/data/merges.json](program/data/merges.json) | Editorially approved passage pairs and reasons for merging missions or attaching supporting evidence. |
| [program/data/raw_inventory.json](program/data/raw_inventory.json) | Expected raw snapshot paths, byte counts, providers and SHA-256 hashes. |
| [program/data/old_detail.csv](program/data/old_detail.csv) | Frozen earlier item-level table used as input during editorial review. |
| [program/data/old_selected.json](program/data/old_selected.json) | Earlier selected passages and extracted assertions used for comparison during review. |
| [program/data/reviewed_old_queue_ids.json](program/data/reviewed_old_queue_ids.json) | Ordered candidate IDs used to reproduce decisions on the earlier review queue. |
| [program/data/other_queue_ids.json](program/data/other_queue_ids.json) | Ordered candidate IDs for the additional review queue. |
| [program/data/extended_aliases.json](program/data/extended_aliases.json) | Additional polity names and spelling variants used in the expanded search. |
| [program/data/residual_candidates.json](program/data/residual_candidates.json) | The 266 additional candidates identified by that search. |
| [program/data/scan_summary.json](program/data/scan_summary.json) | Counts from the initial scan and its reconciliation with earlier candidate boundaries. |
| [program/data/source_manifest.json](program/data/source_manifest.json) | Per-source parsing statistics, coverage and file metadata from the main scan. |
| [program/data/volumes.json](program/data/volumes.json) | Recognized volume sections with source positions and parsing metadata. |
| [program/data/substring_overlaps.json](program/data/substring_overlaps.json) | Candidate pairs flagged because one passage overlaps another as a substring. |
| [program/data/supplemental_fulltext_hits.json](program/data/supplemental_fulltext_hits.json) | Keyword hits in the four supplementary texts, with offsets, line numbers and surrounding text. |
| [program/data/supplemental_manifest.json](program/data/supplemental_manifest.json) | File hashes, sizes and full-text keyword hit counts for supplementary sources. |
| [program/data/chongzhen_fullscan.json](program/data/chongzhen_fullscan.json) | Polity-and-tribute matches produced by the dedicated full-text scan of the Chongzhen annals. |
| [program/sources/candidates.json](program/sources/candidates.json) | Earlier candidate index used to preserve IDs and recover passages whose boundaries changed. |
| [program/sources/chongzhen_candidates.json](program/sources/chongzhen_candidates.json) | Earlier candidate index for the Chongzhen annals. |
| [program/sources/wikisource_candidates.json](program/sources/wikisource_candidates.json) | Reference candidate set from the Qing Taizong Wikisource transcription, also written by the Wikisource extractor. |
| [program/sources/qing_taizong_pages.json](program/sources/qing_taizong_pages.json) | Full text, titles and revision IDs for the 65 fixed Qing Taizong volumes. |
| [program/sources/github_directory.json](program/sources/github_directory.json) | Archived GitHub directory listing for the Daizhige source collection. |
| [program/sources/old_corpus_manifest.json](program/sources/old_corpus_manifest.json) | Earlier inventory of source filenames, repository paths, URLs, hashes and download status. |
