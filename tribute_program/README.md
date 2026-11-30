# Ming–Qing Tribute Database

This directory contains the programs and audit files used to compile 1,851 tribute records dated 1369–1891. The [published dataset](../data/tribute_data.csv) is ready to use. The original program export, [output/tribute_data.cvs](output/tribute_data.cvs), contains the same CSV data.

## Historical sources

The full-text sources for the local `raw/` directory can be obtained from the following collections.

- **Ming and Qing Veritable Records.** The main corpus comes from the `史藏/别史` directory of the Daizhige collection. This link points to the exact Git revision used to build the database. [Daizhige source texts on GitHub](https://github.com/garychowcmu/daizhigev20/tree/4a6d6f2088825f132521d848c2ea86cf9c9a7620/史藏/别史)
- **Veritable Records of Qing Taizong.** The database uses 65 fixed revisions from Chinese Wikisource. The revision ID and text for each volume are preserved in the [revision snapshot](program/sources/qing_taizong_pages.json). [Wikisource volume index](https://zh.wikisource.org/wiki/清實錄/太宗文皇帝實錄)
- **Veritable Records of Qing Taizu, Kangxi edition.** This transcription was used for supplementary checks. [Wikisource edition](https://zh.wikisource.org/zh-hant/清實錄/太祖高皇帝實錄_%28康熙本%29)

## Source verification

To repeat the full-text scan or verify a rebuild, restore the source files under `tribute_program/raw/`. The [source inventory](program/data/raw_inventory.json) lists the expected paths and SHA-256 hashes. The [coverage table](output/source_coverage.csv) identifies the volumes scanned, and the [candidate audit](output/candidate_audit.csv) records why individual passages were included or excluded.