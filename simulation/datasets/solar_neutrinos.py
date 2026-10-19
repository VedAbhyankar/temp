"""The measured solar neutrino fluxes and rates that the proton–proton chain's presets are set beside (Tier 14e.3).

Each figure is read as its source prints it, with the standard uncertainty the source states; where a source prints
two uncertainties (statistical and systematic), the total is their quadrature sum (JCGM 100:2008, 5.1.2), and where
it prints asymmetric ones, their symmetric average is the labelled estimate. The least count is the printed digit.

- Homestake (Cleveland et al. 1998): the chlorine detector's rate, 2.56 ± 0.16 (stat) ± 0.16 (syst) SNU, one SNU =
  10⁻³⁶ captures per target atom per second, least count 0.01 SNU. The total: 0.226 SNU.
- SNO (2002): the 8B flux from the charged-current reaction, 1.76 ± 0.05 (stat) ± 0.09 (syst) × 10⁶ cm⁻² s⁻¹, least
  count 0.01 × 10⁶; and from the neutral-current reaction, 5.09 (+0.44, −0.43) (stat) (+0.46, −0.43) (syst) × 10⁶
  cm⁻² s⁻¹, least count 0.01 × 10⁶, symmetrised to 5.09 ± 0.62 (the labelled estimate of its asymmetry).

The Borexino pp flux (2014) is the one measured pp flux held; its total uncertainty is read from a 2015 slide summary; the paper's text was not read (see its source). No prediction of the standard solar model's pp flux or the Homestake rate is
held: the Bahcall predictions were not read from their sources in this build. The SNO and Homestake figures measure other
fluxes than the pp flux and carry no verdict against it.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

RATE = Dimension(time=-1)  # SNU: captures per target atom per second
FLUX = Dimension(length=-2, time=-1)  # per square metre per second: 1 cm⁻² s⁻¹ is 10⁴ m⁻² s⁻¹

HOMESTAKE_SOURCE = Source(
    "B. T. Cleveland et al., 'Measurement of the Solar Electron Neutrino Flux with the Homestake Chlorine Detector', "
    "The Astrophysical Journal 496, 505 (1998), doi:10.1086/305343",
    where="the abstract: 2.56 ± 0.16 (statistical) ± 0.16 (systematic) SNU from 108 extractions",
    url="https://doi.org/10.1086/305343",
)

SNO_SOURCE = Source(
    "SNO Collaboration, 'Direct evidence for neutrino flavor transformation from neutral-current interactions in the "
    "Sudbury Neutrino Observatory', arXiv:nucl-ex/0204008 (2002)",
    where="the abstract: charged-current 1.76 ± 0.05 (stat.) ± 0.09 (syst.) × 10⁶ cm⁻² s⁻¹ at a 5 MeV threshold; "
    "neutral-current 5.09 (+0.44 −0.43) (stat.) (+0.46 −0.43) (syst.) × 10⁶ cm⁻² s⁻¹. The journal reference is not "
    "read in this build.",
    url="https://arxiv.org/abs/nucl-ex/0204008",
)

BOREXINO_SOURCE = Source(
    "Borexino Collaboration, 'Neutrinos from the primary proton–proton fusion process in the Sun', Nature 512, 383 "
    "(2014), doi:10.1038/nature13702",
    where="the flux (6.6 ± 0.7) × 10¹⁰ cm⁻² s⁻¹ is read from a 2015 Borexino slide summary (a conference deck found by "
    "search); the paper's text was not read; the abstract, read in part, gives 99 per cent of the Sun's power from pp "
    "neutrinos, 3.84 × 10³³ erg s⁻¹. The stat and syst split of the flux is not read: the total is as the slides give it.",
    url="https://doi.org/10.1038/nature13702",
)

SOLAR_NEUTRINOS = Dataset(
    "SOLAR_NEUTRINOS",
    "The Homestake rate and the SNO fluxes of 8B neutrinos, each with its source's uncertainty",
    HOMESTAKE_SOURCE,
    [
        measured(
            "Homestake chlorine rate, SNU",
            "2.56e-36",
            "0.226e-36",
            RATE,
            HOMESTAKE_SOURCE,
            note="2.56 ± 0.16 (stat) ± 0.16 (syst) SNU, quadrature total 0.226 SNU; least count 0.01 SNU",
        ),
        measured(
            "SNO 8B charged-current flux, cm^-2 s^-1",
            "1.76e10",
            "0.103e10",
            FLUX,
            SNO_SOURCE,
            note="1.76 ± 0.05 (stat) ± 0.09 (syst) × 10⁶ cm⁻² s⁻¹, quadrature total 0.103; least count 0.01 × 10⁶",
        ),
        measured(
            "SNO 8B neutral-current flux, cm^-2 s^-1",
            "5.09e10",
            "0.62e10",
            FLUX,
            SNO_SOURCE,
            note="5.09 (+0.44 −0.43) (stat) (+0.46 −0.43) (syst) × 10⁶ cm⁻² s⁻¹; symmetrised: stat 0.435, syst 0.445, "
            "total 0.62 (a labelled estimate); least count 0.01 × 10⁶",
        ),
        measured(
            "Borexino pp flux, cm^-2 s^-1",
            "6.6e14",
            "0.7e14",
            FLUX,
            BOREXINO_SOURCE,
            note="UNVERIFIED against the paper: (6.6 ± 0.7) × 10¹⁰ cm⁻² s⁻¹ as the 2015 slide summary gives it, total uncertainty; least count "
            "0.1 × 10¹⁰; the stat and syst split not read",
        ),
    ],
    note="Measured rates and fluxes. The Bahcall prediction of the pp flux is not read; the Borexino value is the only "
    "measured pp flux held, and it is compared with the luminosity constraint's range in the presets.",
)
