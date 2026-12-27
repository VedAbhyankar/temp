"""The neutral partner of charged_head_on (Q / M = 0, coordinate separation 8.002: Zilhao et al. 2012, run d08q00,
5.1e-4 of the mass in the l = 2 wave), so the charge's effect is read as a ratio at one resolution."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("charged_head_on", Path(__file__).with_name("charged_head_on.py"))
_ch = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ch)
BOXES, RUN = _ch.BOXES, _ch.RUN


def build(h0=2.0):
    return _ch.build(h0, 0.0)
