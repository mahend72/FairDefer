"""Scenario definitions must remain independent and all requested sweeps exist."""
from pathlib import Path
import yaml
from fairdefer.experiments import methods_for


def test_sweep_cardinality_and_ablations():
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    assert len(list(methods_for(cfg, "pareto"))) == 65
    assert len(list(methods_for(cfg, "main"))) == 8
    methods = dict(methods_for(cfg, "ablation"))
    assert methods["Only Def"].eo is None
    assert methods["Only Def"].cost is None
    assert methods["Only Cost"].deferral is None
    assert methods["Only Conc"].cost is None
    assert methods["All"].eo is None
