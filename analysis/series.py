"""Aggregate parsed CSV records, keeping the manuscript's header-inclusive row IDs."""
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

WINDOWS = {"Ming": (1369, 1626), "Qing": (1644, 1891)}
DYNASTIES = {"明": "Ming", "清": "Qing"}
GROUPS = {
    "Ming": ("Korea", "Ryukyu", "Siam", "Vietnam", "Champa", "Java", "Japan"),
    "Qing": ("Korea", "Ryukyu", "Siam", "Vietnam"),
}
LABELS = {
    "Korea": ("高丽", "朝鲜"),
    "Ryukyu": ("琉球", "琉球（中山）", "琉球（山南）", "琉球（山北）", "琉球（山东，原文）"),
    "Siam": ("暹罗",),
    "Vietnam": ("安南", "越南"),
    "Champa": ("占城",),
    "Java": ("爪哇",),
    "Japan": ("日本",),
}
GROUP_BY_LABEL = {label: group for group, labels in LABELS.items() for label in labels}
B1_ROWS = (227, 228, 243, 583, 599, 651, 662, 674, 936, 962, 980, 995, 1013, 1051,
           1072, 1631, 1634, 1639, 1643, 1651, 1812, 1816, 1544, 1547, 1549, 1552, 1554)


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, records):
    rows = iter(records)
    first = next(rows)
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(first), lineterminator="\n")
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(rows)


def aggregate(path, out):
    rows = read_csv(path)
    counts = Counter()
    short_text = Counter()
    passages = defaultdict(set)
    audit = []
    for row_id, row in enumerate(rows, start=2):
        year = int(row["年份"])
        dynasty = DYNASTIES[row["王朝"]]
        label = row["朝贡国"]
        group = GROUP_BY_LABEL.get(label)
        text = row["史料原文"]
        first, last = WINDOWS[dynasty]
        if group is None:
            status = "outside_seven_groups"
        elif group not in GROUPS[dynasty]:
            status = "outside_dynasty_groups"
        elif not first <= year <= last:
            status = "outside_window"
        else:
            status = "included"
            key = (dynasty, group, year)
            counts[key] += 1
            passages[key].add("".join(text.split()))
            short_text[key] += int(len(text) <= 3000)
        audit.append(dict(csv_row=row_id, dynasty=dynasty, year=year, original_label=label,
                          group=group or "", selection=status, chars=len(text),
                          text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                          source_title=row["来源题名"], volume=row["卷号"]))
    write_csv(out / "row_audit.csv", audit)
    write_csv(out / "targeted_passages_B1.csv",
              (dict(csv_row=i, **rows[i - 2]) for i in B1_ROWS))
    series = {}
    summary = []
    for dynasty, groups in GROUPS.items():
        first, last = WINDOWS[dynasty]
        for group in groups:
            annual = []
            for year in range(first, last + 1):
                key = (dynasty, group, year)
                annual.append(dict(dynasty=dynasty, group=group, year=year, y_t=counts[key],
                                   source_groups=len(passages[key]), short_text_rows=short_text[key],
                                   annual_presence=int(counts[key] > 0), coverage_verified=False))
            series[dynasty, group] = annual
            positive = [r["year"] for r in annual if r["y_t"] > 0]
            summary.append(dict(dynasty=dynasty, group=group, records=sum(r["y_t"] for r in annual),
                                source_groups=sum(r["source_groups"] for r in annual),
                                positive_years=len(positive), first_record=min(positive),
                                last_record=max(positive)))
    write_csv(out / "annual_counts.csv", (r for years in series.values() for r in years))
    write_csv(out / "sample_summary.csv", summary)
    return series, summary
