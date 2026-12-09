"""Drum-kit stem splitting (DrumSep MDX23C).

Takes the `drums` stem Demucs already produced and splits it into six pieces:
kick, snare, toms, hi-hat, ride and crash. Uses `mdxnet-infer`, the
inference-only wrapper around the MDX23C TFC-TDF network.

Design notes:
  - Best-effort and additive: a failure here must NOT fail the whole job. The
    six Demucs stems are already valid results; losing them because an optional
    drum pass failed would be a strictly worse outcome than shipping five stems.
  - Runs as a one-shot subprocess per job (unlike demucs_worker.py). DrumSep is
    a short pass over an already-isolated stem, and the persistent-worker
    machinery exists to amortize torch import + model load across many jobs --
    here the model is fetched from a local cache after the first run, so the
    per-job cost is dominated by the pass itself, not the load.
  - The output names are prefixed (`drums_kick`, ...) so they sort next to the
    Demucs `drums` stem and stay unambiguous in the mixer.
"""

from __future__ import annotations

import json
import logging
import subprocess
import sys
from pathlib import Path

from app.core.config import TIMEOUT_FFMPEG, ffmpeg_executable
from app.core.registry import set_proc

logger = logging.getLogger("stemdeck.pipeline")

# mdxnet-infer writes <input_stem>_<piece>.wav into the output directory.
DRUM_PIECES: tuple[str, ...] = (
    "kick",
    "snare",
    "toms",
    "hh",
    "ride",
    "crash",
)

# Full stem names as they appear in the mixer / registry.
DRUM_SUBSTEM_NAMES: tuple[str, ...] = tuple(f"drums_{p}" for p in DRUM_PIECES)


def _mdxnet_bin() -> str:
    """Path to the mdxnet-infer entry point, resolved from the running
    interpreter so a packaged layout finds it without PATH help."""
    exe = Path(sys.executable).with_name("mdxnet-infer.exe")
    if exe.is_file():
        return str(exe)
    # Source checkout: the venv script lives in <venv>/Scripts/
    script = Path(sys.executable).parent / "mdxnet-infer"
    if script.is_file():
        return str(script)
    return "mdxnet-infer"


def split_drums(drums_wav: Path, job_dir: Path, timeout: int = TIMEOUT_FFMPEG) -> list[str]:
    """Split `drums_wav` into six pieces under `<job_dir>/drum_stems/`, then copy
    them to the job's final `<job_dir>/stems/` directory.

    The copy target is `stems/`, not the Demucs output dir: `collect()` moves
    the Demucs stems into `stems/` and then deletes the Demucs dir, so anything
    left behind in the Demucs dir is discarded. Doing the copy here means the
    drum pieces land in the same place the six Demucs stems do, and the
    registry / mixer / exporter see them as ordinary stems of the job.

    Returns the list of produced stem names (subset of DRUM_SUBSTEM_NAMES).
    Raises nothing: a failure is logged and returns [] so the caller keeps the
    five already-valid stems.
    """
    if not drums_wav.is_file():
        logger.warning("drums stem missing, skipping drum-kit split: %s", drums_wav)
        return []

    out_dir = job_dir / "drum_stems"
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        _mdxnet_bin(),
        str(drums_wav),
        "-o",
        str(out_dir),
        "--model",
        "drumsep-6stem",
    ]
    logger.info("splitting drum kit: %s", " ".join(cmd))

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        set_proc("drumsep", proc)
        try:
            _, err = proc.communicate(timeout=timeout)
        finally:
            set_proc("drumsep", None)
    except Exception as e:
        logger.warning("drum-kit split failed to start: %s", e)
        return []

    if proc.returncode != 0:
        tail = (err or b"").decode("utf-8", "replace").strip()
        logger.warning(
            "drum-kit split exited %s; keeping %d stems. tail:\n%s",
            proc.returncode,
            5,
            "\n".join(tail.splitlines()[-10:]) or "(no stderr)",
        )
        return []

    return copy_drum_stems(job_dir, job_dir / "stems")


def copy_drum_stems(job_dir: Path, stems_root: Path) -> list[str]:
    """Copy the drum-kit pieces from `<job_dir>/drum_stems/` into `stems_root`.

    Keeps the originals in `drum_stems/` as the provenance of the split; the
    copies are what the mixer and the exporter serve. Callers pass
    `job_dir / "stems"` -- the directory `collect()` builds -- so the pieces
    survive the Demucs intermediate-dir cleanup.
    """
    src_dir = job_dir / "drum_stems"
    if not src_dir.is_dir():
        return []

    stems_root.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for piece in DRUM_PIECES:
        src = src_dir / f"drums_{piece}.wav"
        if not src.is_file():
            continue
        dst = stems_root / f"drums_{piece}.wav"
        try:
            dst.write_bytes(src.read_bytes())
            copied.append(f"drums_{piece}")
        except OSError:
            logger.warning("could not copy %s", src, exc_info=True)
    return copied
