"""Rebuild the source database and reproduce the statistical results from the repository root."""
import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROGRAM = ROOT / "tribute_program" / "program"
RAW = PROGRAM.parent / "raw"
REFERENCE = ROOT / "reference"
INPUT = ROOT / "data" / "tribute_data.csv"
PAPER_HASH = "bf21d65e10bfee17e40b52ac4c1c0674747295b7e1f27934e88dfaa1faad8122"


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
        return h.hexdigest()


def prepare_sources():
    inventory = json.loads((PROGRAM / "data/raw_inventory.json").read_text(encoding="utf-8"))
    for entry in inventory:
        path = RAW / entry["path"]
        packed = path.with_suffix(path.suffix + ".gz")
        if not packed.is_file():
            continue
        if path.exists():
            if digest(path) != entry["sha256"]:
                raise ValueError(f"Existing snapshot differs from the manifest: {path}")
            continue
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            with gzip.open(packed, "rb") as src, temporary.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            if digest(temporary) != entry["sha256"]:
                raise ValueError(f"Packed snapshot differs from the manifest: {packed}")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def run_database(out, rescan):
    prepare_sources()
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    env.pop("PYTHONOPTIMIZE", None)  # The supplied verifier uses assertions.

    def run(script, destination):
        subprocess.run([sys.executable, "-X", "utf8", str(PROGRAM / script),
                        "--out", str(destination)], check=True, env=env)
    db = out / "database"
    run("rebuild.py", db)
    rebuilt = db / "tribute_data.cvs"
    if any(digest(p) != PAPER_HASH for p in (INPUT, rebuilt, PROGRAM.parent / "output/tribute_data.cvs")):
        raise ValueError("The supplied CSV, original export and rebuilt export must match Appendix A.")
    if rescan:
        target = out / "rescan"
        run("rescan.py", target)
        comparison = json.loads((target / "comparison.json").read_text(encoding="utf-8"))
        if (comparison["discovered_candidates"] != 3442 or comparison["new_ids_requiring_a_new_review"]
                or comparison["frozen_ids_not_rediscovered"]):
            raise ValueError(f"Candidate IDs differ. See {target / 'comparison.json'}")
    return rebuilt


def run_analysis(data, out, core_only, ming_short_end):
    import numpy as np
    import scipy
    from analysis.checks import math_checks, verify_tables
    from analysis.model import fit_series, segment_estimates
    from analysis.series import WINDOWS, aggregate, write_csv
    out.mkdir(parents=True, exist_ok=True)
    series, samples = aggregate(data, out)
    fits, model_rows, segments, ratios = {}, [], [], []
    for (dynasty, group), rows in series.items():
        first = WINDOWS[dynasty][0]
        fit = fit_series([r["y_t"] for r in rows])
        fits[dynasty, group] = fit
        key = dict(dynasty=dynasty, group=group)
        k = len(fit.cuts)
        model_rows.append(dict(**key, selected_k=k, p_selected=fit.p_k[k], p_any=1 - fit.p_k[0],
                               change_years=" ".join(str(first + s) for s in fit.cuts),
                               **{f"p{i}": p for i, p in enumerate(fit.p_k)}))
        parts, changes = segment_estimates(fit, first)
        segments.extend(key | r for r in parts)
        ratios.extend(key | r for r in changes)
    write_csv(out / "model_summary.csv", model_rows)
    write_csv(out / "segments.csv", segments)
    write_csv(out / "rate_ratios.csv", ratios)
    checks = verify_tables(REFERENCE, samples, model_rows, segments, out)
    info = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__,
                input_sha256=PAPER_HASH, main_records=sum(r["records"] for r in samples),
                series=len(series), group_years=sum(map(len, series.values())), math_checks=math_checks(),
                verified_printed_values=checks, mode="core" if core_only else "full")
    if not core_only:
        import matplotlib
        from analysis.experiments import sensitivities, simulate, uncertainty
        from analysis.figures import plot_all
        print("Sampling posterior distributions and fitting sensitivity specifications ...", flush=True)
        annual = uncertainty(fits, REFERENCE, out)
        settings = sensitivities(series, fits, out, ming_short_end)
        print("Running 480 simulations ...", flush=True)
        simulation = simulate(REFERENCE, out)
        plot_all(out, annual, model_rows, ratios, settings, simulation)
        info.update(matplotlib=matplotlib.__version__, posterior_draws_per_series=3000,
                    prior_draws_per_dynasty=15000, sensitivity_fits=len(settings),
                    simulations=sum(r["replicates"] for r in simulation),
                    short_window_ends={"Ming": ming_short_end, "Qing": 1850},
                    posterior_seed_base=20261007, prior_seed=841726, simulation_seed=94072026)
    (out / "run_summary.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--database-only", action="store_true", help="Use only the Python standard library.")
    mode.add_argument("--core-only", action="store_true", help="Recompute and check Tables 1–3 and Figure 3.")
    parser.add_argument("--rescan", action="store_true", help="Also rediscover candidate IDs from the texts.")
    parser.add_argument("--out", type=Path, default=ROOT / "build", help="Directory for generated outputs.")
    parser.add_argument("--ming-short-end", type=int, default=1600,
                        help="Sensitivity-only Ming end year (unspecified in the manuscript; default 1600).")
    args = parser.parse_args()
    if not 1388 <= args.ming_short_end < 1626:
        parser.error("--ming-short-end must lie between 1388 and 1625.")
    out = args.out.resolve()
    protected = [ROOT / name for name in ("tribute_program", "data", "docs", "analysis", "reference", "results")]
    if out == ROOT or any(out.is_relative_to(p) for p in protected):
        parser.error("Choose a separate output directory, e.g. build.")
    out.mkdir(parents=True, exist_ok=True)
    # Finish calculation and validation before replacing the files from a previous run.
    with tempfile.TemporaryDirectory(prefix=".tribute-run-", dir=out) as work:
        stage = Path(work)
        rebuilt = run_database(stage, args.rescan)
        if not args.database_only:
            run_analysis(rebuilt, stage / "analysis", args.core_only, args.ming_short_end)
        files = (p for p in stage.rglob("*") if p.is_file())
        for path in sorted(files, key=lambda p: (p.name == "run_summary.json", p)):
            destination = out / path.relative_to(stage)
            destination.parent.mkdir(parents=True, exist_ok=True)
            path.replace(destination)


if __name__ == "__main__":
    main()
