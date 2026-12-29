import json
import sys

from truthtable import run


def test_summary_includes_resumed_rows_for_this_model_and_context(tmp_path, monkeypatch, capsys):
    out = tmp_path / "results.jsonl"
    row = dict(id="a", phrasing=0, model="m", context="c0", run=1)
    rows = [dict(row, **{"pass": True}), dict(row, phrasing=1, **{"pass": None}),
            dict(row, model="other", **{"pass": True}), dict(row, context="c1", **{"pass": False})]
    out.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["run", "suite", "db", str(out), "--model", "m", "--cmd", "fake"])
    monkeypatch.setattr(run, "load", lambda _: [{"id": "a", "question": ["first", "second", "third"]}])
    monkeypatch.setattr(run, "connect", lambda _: None)
    monkeypatch.setattr(run, "schema_ddl", lambda _: "")
    monkeypatch.setattr(run, "run_cmd", lambda *args: dict(sql=None, answer_text="", steps=0, messages=[]))
    for _ in range(2):
        run.main()
        assert capsys.readouterr().out.splitlines()[-1] == "1/2 right, 1 to grade by hand"
    assert len(out.read_text(encoding="utf-8").splitlines()) == 5
