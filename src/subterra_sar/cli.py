"""Runnable CLI: python -m subterra_sar.cli scan --target thar_jaisalmer_core"""
from __future__ import annotations

import argparse
import json
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="subterra-sar",
        description="Dual-frequency NISAR subsurface paleochannel discovery "
                    "with adversarial falsification.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    scan = sub.add_parser("scan", help="Execute an end-to-end scan")
    scan.add_argument("--target", required=True,
                      help="target id from configs/targets.yaml")
    scan.add_argument("--mode", choices=["auto", "live", "synthetic"],
                      default="auto",
                      help="auto: live attempt + synthetic validation "
                           "fallback; live: strict, no fallback")
    scan.add_argument("--seed", type=int, default=42)
    scan.add_argument("--config", default=None)
    scan.add_argument("--root", default=None)
    scan.add_argument("--stage", choices=["all", "ingest", "science"],
                      default="all",
                      help="live mode: ingest (network phase, writes "
                           "data/interim cache), science (from cache), or "
                           "all")
    scan.add_argument("--glo30-field", action="store_true",
                      help="build the Gate-2.5 GLO-30 dune-crest orientation "
                           "field (public Copernicus DEM, anonymous S3)")

    audit = sub.add_parser("audit", help="Rebuild AUDIT_CERTIFICATE.md")
    audit.add_argument("--root", default=None)

    args = parser.parse_args(argv)

    if args.cmd == "scan":
        from .orchestrator import Orchestrator
        orch = Orchestrator(config_path=args.config, root=args.root)
        report = orch.run_target(args.target, mode=args.mode, seed=args.seed,
                                 live_stage=getattr(args, "stage", "all"),
                                 build_glo30_field=getattr(
                                     args, "glo30_field", False))
        orch._finalize()
        summary = {
            "target": args.target,
            "mode": args.mode,
            "live_outcome": (report.get("live", {}) or {}).get("outcome"),
            "live_scan_status": (report.get("live_scan") or {}).get("status"),
            "live_scan": {
                "granule": (report.get("live_scan") or {}).get("granule_id"),
                "s_band": (report.get("live_scan") or {}).get("s_band"),
                "pol_mode": (report.get("live_scan") or {}).get("pol_mode"),
                "n_candidates": (report.get("live_scan") or {})
                .get("n_candidates"),
                "n_screened": (report.get("live_scan") or {}).get("n_screened"),
                "n_verified": (report.get("live_scan") or {}).get("n_verified"),
            },
            "synthetic_validation": {
                k: v for k, v in (report.get("synthetic_validation")
                                  or {}).items() if k != "verified"},
            "n_verified_synthetic": len(
                (report.get("synthetic_validation") or {}).get("verified", [])),
        }
        print(json.dumps(summary, indent=2, default=str))
        return 0

    if args.cmd == "audit":
        from .orchestrator import Orchestrator
        from .audit.truth_verifier import build_audit_certificate
        from pathlib import Path
        orch = Orchestrator(root=args.root)
        with open(orch.root / "state" / "run_manifest.json") as fh:
            manifest = json.load(fh)
        out = build_audit_certificate(
            manifest, orch.root / "catalog" / "AUDIT_CERTIFICATE.md")
        print(f"audit certificate rebuilt: {out}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
