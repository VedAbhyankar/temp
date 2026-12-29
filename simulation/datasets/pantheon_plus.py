"""The Pantheon+SH0ES distance table, read from its saved release file (A18.2 on the fit).

The file is the release's Pantheon+SH0ES.dat, retrieved 2026-10-12 (its provenance note beside it in
simulation/datasets/files/): 1701 supernovae, with the redshift zHD, the distance modulus MU_SH0ES and its
diagonal standard uncertainty MU_SH0ES_ERR_DIAG. The release's full covariance matrix is not read.

Scolnic et al., ApJ 938, 113 (2022), DOI 10.3847/1538-4357/ac8b7a; Brout et al., ApJ 938, 110 (2022),
DOI 10.3847/1538-4357/ac8e04 (both Crossref checked 2026-10-12).
"""

from pathlib import Path

from simulation.epistemic.data import Source

FILE = Path(__file__).resolve().parent / "files" / "Pantheon+SH0ES_2026-10-12.dat"
LOW_REDSHIFT = 0.01  # the cut below which peculiar velocities dominate a supernova's redshift


def table(path=FILE, z_min=LOW_REDSHIFT):
    """(zs, mus, sigmas) for the supernovae with zHD above z_min, from the release's columns."""
    lines = path.read_text(encoding="utf-8").split("\n")
    header = lines[0].split()
    iz, imu, ie = header.index("zHD"), header.index("MU_SH0ES"), header.index("MU_SH0ES_ERR_DIAG")
    zs, mus, sigmas = [], [], []
    for line in lines[1:]:
        cells = line.split()
        if not cells:
            continue
        z = float(cells[iz])
        if z <= z_min:
            continue
        zs.append(z)
        mus.append(float(cells[imu]))
        sigmas.append(float(cells[ie]))
    return zs, mus, sigmas


PANTHEON_PLUS = Source(
    "D. M. Scolnic et al., ApJ 938, 113 (2022), DOI 10.3847/1538-4357/ac8b7a; D. Brout et al., ApJ 938, 110 "
    "(2022), DOI 10.3847/1538-4357/ac8e04 (the Pantheon+ release)",
    where="the release's Pantheon+SH0ES.dat (1701 supernovae; MU_SH0ES and MU_SH0ES_ERR_DIAG). The fit's Omega_m "
    "is computed here from the diagonal errors (A18.2), and is printed nowhere in the release",
    url="https://doi.org/10.3847/1538-4357/ac8e04",
)
