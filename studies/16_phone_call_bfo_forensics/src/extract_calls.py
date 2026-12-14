"""Extract and verify all Call 1 (18:39-18:41 UTC) and Call 2 (23:13-23:15 UTC)
bursts directly from the official ATSB / Malaysia DCA Inmarsat Data Communication Logs PDF.

Primary source:
- MH370 Data Communication Logs (released 27 May 2014, 47 pages):
  - Main log: Pages 40-41
  - Appendix 1 (Call 1): Pages 42-45 (84 C-Channel + 2 P-Channel messages)
  - Appendix 2 (Call 2): Pages 46-47 (48 C-Channel + 1 P-Channel messages)
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

import pymupdf

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
PDF_PATH = DATA_DIR / "MH370_Data_Communication_Logs.pdf"

ROW_RE = re.compile(
    r"^(\d/03/2014)\s+(\d\d):(\d\d):(\d\d\.\d+)\s+(\S+)\s+(IOR)\s+(\d+)\s+(\d+)\s+"
    r"([PRC]-Channel\s+[TR]X)\s+(.+)$"
)


def hms_to_sec(h: int, m: int, s: float, next_day: bool = False) -> float:
    """Seconds since 2014-03-07 00:00:00 UTC."""
    return (86400.0 if next_day else 0.0) + h * 3600.0 + m * 60.0 + float(s)


def extract_phone_call_logs(pdf_path: Path = PDF_PATH) -> dict[str, Any]:
    """Parse Pages 40-47 of the official Inmarsat PDF into structured Call 1 & Call 2 records."""
    doc = pymupdf.open(str(pdf_path))
    if len(doc) != 47:
        raise ValueError(f"Expected 47-page official Inmarsat PDF, got {len(doc)} pages")

    rows: list[dict[str, Any]] = []
    for pno in range(39, len(doc)):
        words = doc[pno].get_text("words")
        lines: list[list[Any]] = []
        for w in sorted(words, key=lambda x: (round(x[1], 1), x[0])):
            if not lines or abs(w[1] - lines[-1][0][1]) > 4.0:
                lines.append([w])
            else:
                lines[-1].append(w)

        for ln in lines:
            ln = sorted(ln, key=lambda x: x[0])
            txt = " ".join(w[4] for w in ln)
            m = ROW_RE.match(txt)
            if not m:
                continue
            date_s, hh_s, mm_s, ss_s, chan, region, ges_id, unit_id, chtype, rest = m.groups()
            next_day = date_s.startswith("8/")
            t_sec = hms_to_sec(int(hh_s), int(mm_s), float(ss_s), next_day=next_day)
            bfo: float | None = None
            bto: float | None = None
            su = rest.strip()

            if chtype == "C-Channel RX":
                m2 = re.match(r"^(.*)\s+(-?\d+)$", su)
                if not m2:
                    raise ValueError(f"Missing BFO on C-Channel RX row (p.{pno+1}): {txt}")
                su = m2.group(1).strip()
                bfo = float(m2.group(2))
            elif chtype == "R-Channel RX":
                m2 = re.match(r"^(.*)\s+(-?\d+)\s+(-?\d+)$", su)
                if m2:
                    su = m2.group(1).strip()
                    bfo = float(m2.group(2))
                    bto = float(m2.group(3))

            rows.append(
                {
                    "page": pno + 1,
                    "source_section": "main_log" if pno in (39, 40) else (
                        "appendix_1" if pno in (41, 42, 43, 44) else "appendix_2"
                    ),
                    "date": date_s,
                    "time_utc": f"{hh_s}:{mm_s}:{ss_s}",
                    "t_sec": round(t_sec, 6),
                    "channel": chan,
                    "ocean_region": region,
                    "ges_id_octal": ges_id,
                    "channel_unit_id": int(unit_id),
                    "channel_type": chtype,
                    "su_type": su,
                    "bfo_hz": bfo,
                    "bto_us": bto,
                }
            )

    call1_all = sorted(
        [r for r in rows if r["time_utc"].startswith(("18:39:", "18:40:", "18:41:"))],
        key=lambda r: (r["t_sec"], r["page"], r["channel"]),
    )
    call2_all = sorted(
        [r for r in rows if r["time_utc"].startswith(("23:13:", "23:14:", "23:15:"))],
        key=lambda r: (r["t_sec"], r["page"], r["channel"]),
    )

    call1_rx = [r for r in call1_all if r["channel_type"] == "C-Channel RX"]
    call2_rx = [r for r in call2_all if r["channel_type"] == "C-Channel RX"]

    # Exact verification against Ashton et al. (2015) Table 6 and PDF Appendix headers
    assert len(call1_rx) == 51, f"Expected 51 Call 1 RX bursts, got {len(call1_rx)}"
    assert len(call2_rx) == 29, f"Expected 29 Call 2 RX bursts, got {len(call2_rx)}"
    assert len(call1_all) == 92, f"Expected 92 total Call 1 rows, got {len(call1_all)}"
    assert len(call2_all) == 53, f"Expected 53 total Call 2 rows, got {len(call2_all)}"
    assert all(r["bto_us"] is None for r in call1_all), "C-Channel has no BTO"
    assert all(r["bto_us"] is None for r in call2_all), "C-Channel has no BTO"

    return {
        "source_pdf": str(pdf_path.name),
        "call1": {
            "label": "Call 1 (18:39-18:41 UTC Unanswered Telephony)",
            "n_total_messages": len(call1_all),
            "n_rx_bursts": len(call1_rx),
            "rx_start_utc": call1_rx[0]["time_utc"],
            "rx_end_utc": call1_rx[-1]["time_utc"],
            "rx_span_sec": round(call1_rx[-1]["t_sec"] - call1_rx[0]["t_sec"], 3),
            "rx_bursts": call1_rx,
            "all_messages": call1_all,
        },
        "call2": {
            "label": "Call 2 (23:13-23:15 UTC Unanswered Telephony)",
            "n_total_messages": len(call2_all),
            "n_rx_bursts": len(call2_rx),
            "rx_start_utc": call2_rx[0]["time_utc"],
            "rx_end_utc": call2_rx[-1]["time_utc"],
            "rx_span_sec": round(call2_rx[-1]["t_sec"] - call2_rx[0]["t_sec"], 3),
            "rx_bursts": call2_rx,
            "all_messages": call2_all,
        },
    }


def write_extracted_datasets(out_dir: Path = DATA_DIR) -> dict[str, Any]:
    data = extract_phone_call_logs(out_dir / "MH370_Data_Communication_Logs.pdf")
    json_path = out_dir / "phone_calls_bursts.json"
    json_path.write_text(json.dumps(data, indent=2) + "\n")

    fieldnames = [
        "page", "source_section", "date", "time_utc", "t_sec",
        "channel", "ges_id_octal", "channel_unit_id", "channel_type",
        "su_type", "bfo_hz", "bto_us",
    ]
    for key, fname in [("call1", "call1_rx_bursts.csv"), ("call2", "call2_rx_bursts.csv")]:
        csv_path = out_dir / fname
        with csv_path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for row in data[key]["rx_bursts"]:
                writer.writerow(row)
    return data


if __name__ == "__main__":
    res = write_extracted_datasets()
    print(
        f"Extracted Call 1: {res['call1']['n_rx_bursts']} RX bursts "
        f"({res['call1']['rx_start_utc']} - {res['call1']['rx_end_utc']}, "
        f"{res['call1']['rx_span_sec']} s)"
    )
    print(
        f"Extracted Call 2: {res['call2']['n_rx_bursts']} RX bursts "
        f"({res['call2']['rx_start_utc']} - {res['call2']['rx_end_utc']}, "
        f"{res['call2']['rx_span_sec']} s)"
    )
