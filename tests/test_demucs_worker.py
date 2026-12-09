"""Tests for the Demucs worker's model fallback protocol."""

import io
import json
import sys
import types

import pytest

from app.pipeline import demucs_worker


def test_nameless_model_writes_stems_to_primary_model_directory(monkeypatch, tmp_path, capsys):
    class Tensor:
        def mean(self, *args):
            return self

        def std(self):
            return self

        def __sub__(self, other):
            return self

        __truediv__ = __sub__
        __mul__ = __sub__
        __add__ = __sub__

        def __getitem__(self, key):
            return self

        def __iter__(self):
            return iter([self])

    model = types.SimpleNamespace(audio_channels=2, samplerate=44100, sources=["vocals"])
    saved = []
    modules = {
        "demucs": types.ModuleType("demucs"),
        "demucs.apply": types.ModuleType("demucs.apply"),
        "demucs.audio": types.ModuleType("demucs.audio"),
        "demucs.separate": types.ModuleType("demucs.separate"),
    }
    modules["demucs.apply"].apply_model = lambda *args, **kwargs: [Tensor()]
    modules["demucs.audio"].save_audio = lambda tensor, path, **kwargs: saved.append(path)
    modules["demucs.separate"].load_track = lambda *args: Tensor()
    for name, module in modules.items():
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.setattr(demucs_worker, "DEMUCS_MODEL", "primary")

    demucs_worker._run_one_job(model, "cpu", {"source": "song.wav", "job_dir": str(tmp_path)})

    assert saved == [str(tmp_path / "primary" / "song" / "vocals.wav")]
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_model_fallback_retries_same_request(monkeypatch, capsys):
    request = {"source": "source.wav", "job_dir": "job", "shifts": 2}
    loads = []
    attempts = []

    def load_model(name, device):
        loads.append((name, device))
        return name

    def run_job(model, device, req):
        attempts.append((model, device, req.copy()))
        if model == "primary":
            raise RuntimeError("primary failed")

    monkeypatch.setattr(demucs_worker, "DEMUCS_MODEL", "primary")
    monkeypatch.setattr(demucs_worker, "DEMUCS_FALLBACK", "fallback")
    monkeypatch.setattr(demucs_worker, "_load_model", load_model)
    monkeypatch.setattr(demucs_worker, "_run_one_job", run_job)
    monkeypatch.setattr(demucs_worker, "arm_parent_watchdog", lambda: None)
    monkeypatch.setattr(sys, "argv", ["demucs_worker", "cpu"])
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(request) + "\n"))

    demucs_worker.main()

    assert loads == [("primary", "cpu"), ("fallback", "cpu")]
    assert attempts == [("primary", "cpu", request), ("fallback", "cpu", request)]
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.splitlines() == [
        "@@MODEL@@primary",
        '@@RETRY@@"primary failed"',
        "@@FALLBACK@@fallback",
        "@@DONE@@",
    ]


@pytest.mark.parametrize("fallback, expected", [("", ['@@ERROR@@"primary failed"']), ("fallback", ['@@RETRY@@"primary failed"', '@@FALLBACK@@fallback', '@@ERROR@@"fallback failed"'])])
def test_terminal_errors_are_emitted_only_after_retries(monkeypatch, capsys, fallback, expected):
    monkeypatch.setattr(demucs_worker, "DEMUCS_MODEL", "primary")
    monkeypatch.setattr(demucs_worker, "DEMUCS_FALLBACK", fallback)
    monkeypatch.setattr(demucs_worker, "_load_model", lambda name, device: name)
    def fail(model, device, req):
        raise RuntimeError(f"{model} failed")
    monkeypatch.setattr(demucs_worker, "_run_one_job", fail)
    monkeypatch.setattr(demucs_worker, "arm_parent_watchdog", lambda: None)
    monkeypatch.setattr(sys, "argv", ["demucs_worker", "cpu"])
    monkeypatch.setattr(sys, "stdin", io.StringIO('{"source":"s","job_dir":"j"}\n'))
    with pytest.raises(SystemExit) as exc:
        demucs_worker.main()
    assert exc.value.code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.splitlines() == ["@@MODEL@@primary", *expected]
