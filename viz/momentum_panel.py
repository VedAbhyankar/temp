"""The Momentum tab: the driven charges' forces and the field's momentum that pays for their
failure to pair (readings.momentum_account, A11.45, A11.53).

Every refresh reads the forces and the momentum theorem's rate, proven: minus the forces' sum,
with their range. The quadrature, which integrates the field's momentum from E and B alone and
takes seconds, runs when its button is pressed, and its rate is shown labelled an estimate
until the scene's time moves on. The panel computes no physics.
"""

from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from simulation import readings


def millinewtons(vector):
    """A vector of forces in N, as quantities or floats, written in mN."""
    values = [1e3 * float(getattr(x, "value", x)) for x in vector]
    return (
        "("
        + ", ".join(f"{x:.5f}" if abs(x) >= 1e-3 or x == 0.0 else f"{x:.3g}" for x in values)
        + ")"
    )


def account_lines(account, checked=None):
    """The page's lines from an account read without the quadrature, and `checked`, one read
    with it at the same time, or None."""
    if account is None:
        return ["Two driven charges or more give the field a momentum to account for."]
    lines = [
        f"Force on {name}: {millinewtons(force)} mN" for name, force in account["forces"].items()
    ]
    lines.append(f"The forces' sum: {millinewtons(account['sum'])} mN")
    lines.append(f"The drivers' share: {millinewtons(account['drivers'])} mN (A11.53)")
    proven = account["field_rate_proven"]
    if proven is None:
        lines.append("The field holds no momentum here: its forces pair exactly.")
        return lines
    radius = 1e3 * max(f.radius for f in proven)
    lines.append(
        f"By the momentum theorem the field's momentum changes at {millinewtons(proven)} mN, "
        f"each within {radius:.2g} mN: proven (A11.45)."
    )
    if checked is not None and checked["field_rate"] is not None:
        verdict = "agrees" if checked["holds"] else "DISAGREES"
        lines.append(
            f"By quadrature of the field's E x B it changes at "
            f"{millinewtons(checked['field_rate'])} mN, estimated within "
            f"{1e3 * checked['estimate']:.2g} mN: it {verdict} with the theorem."
        )
    return lines


class MomentumPanel(QWidget):
    """The theorem's rate at every refresh, the quadrature's on request."""

    def __init__(self):
        super().__init__()
        self.scene, self.checked, self.checked_at = None, None, None
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.check = QPushButton("Check by quadrature")
        self.check.setToolTip(
            "Integrate the field's momentum from E and B over all space, a few seconds of work; "
            "its error is estimated by refinement (A11.45)"
        )
        self.check.clicked.connect(self.run_check)
        row = QHBoxLayout()
        row.addWidget(self.check)
        row.addStretch(1)
        layout = QVBoxLayout(self)
        layout.addLayout(row)
        layout.addWidget(self.text, 1)

    def run_check(self):
        if self.scene is None:
            return
        self.checked = readings.momentum_account(self.scene)
        self.checked_at = self.scene.time.value
        self.refresh(self.scene)

    def refresh(self, scene):
        self.scene = scene
        if self.checked_at != scene.time.value:
            self.checked, self.checked_at = None, None  # the check was of another moment
        account = readings.momentum_account(scene, quadrature=False)
        self.check.setEnabled(account is not None and account["field_rate_proven"] is not None)
        self.text.setText("\n".join(account_lines(account, self.checked)))
