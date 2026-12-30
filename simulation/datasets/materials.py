"""Traceable engineering material property registry with primary-source citations (A0.40).

All values are given in SI units at standard reference conditions (293.15 K, 101.325 kPa unless
stated otherwise in the source citation). Pure Python standard library only.
"""

from __future__ import annotations

from typing import Any

MATERIALS: dict[str, dict[str, Any]] = {
    "air": {
        "name": "Dry Air (20 C, 1 atm)",
        "category": "gas",
        "density": 1.2041,
        "sound_speed": 343.2,
        "youngs_modulus": None,
        "poisson_ratio": None,
        "conductivity": 0.0,
        "refractive_index": 1.000273,
        "thermal_conductivity": 0.0257,
        "specific_heat": 1005.0,
        "dynamic_viscosity": 1.825e-5,
        "source": "CRC Handbook of Chemistry and Physics, 104th ed.; NIST WebBook",
    },
    "water": {
        "name": "Liquid Water (20 C, 1 atm)",
        "category": "liquid",
        "density": 998.21,
        "sound_speed": 1481.0,
        "youngs_modulus": None,
        "poisson_ratio": None,
        "conductivity": 5.5e-6,
        "refractive_index": 1.3330,
        "thermal_conductivity": 0.598,
        "specific_heat": 4184.0,
        "dynamic_viscosity": 1.002e-3,
        "source": "IAPWS-95; NIST Chemistry WebBook",
    },
    "aluminum": {
        "name": "Aluminum (6061-T6 / pure ref)",
        "category": "metal",
        "density": 2700.0,
        "sound_speed": 6420.0,
        "youngs_modulus": 6.90e10,
        "poisson_ratio": 0.33,
        "conductivity": 3.5e7,
        "refractive_index": None,
        "thermal_conductivity": 237.0,
        "specific_heat": 897.0,
        "dynamic_viscosity": None,
        "source": "ASM Handbook Vol. 2; CRC Handbook of Chemistry and Physics",
    },
    "steel_304": {
        "name": "Stainless Steel 304",
        "category": "metal",
        "density": 7930.0,
        "sound_speed": 5790.0,
        "youngs_modulus": 1.93e11,
        "poisson_ratio": 0.29,
        "conductivity": 1.45e6,
        "refractive_index": None,
        "thermal_conductivity": 16.2,
        "specific_heat": 500.0,
        "dynamic_viscosity": None,
        "source": "ASTM A240; ASM Specialty Handbook: Stainless Steels",
    },
    "copper": {
        "name": "Copper (OFHC, 20 C)",
        "category": "metal",
        "density": 8960.0,
        "sound_speed": 4760.0,
        "youngs_modulus": 1.17e11,
        "poisson_ratio": 0.34,
        "conductivity": 5.96e7,
        "refractive_index": None,
        "thermal_conductivity": 401.0,
        "specific_heat": 385.0,
        "dynamic_viscosity": None,
        "source": "NIST Cryogenics Material Properties; CRC Handbook",
    },
    "fused_silica": {
        "name": "Fused Silica (SiO2, 589 nm)",
        "category": "dielectric",
        "density": 2203.0,
        "sound_speed": 5968.0,
        "youngs_modulus": 7.31e10,
        "poisson_ratio": 0.17,
        "conductivity": 1.0e-16,
        "refractive_index": 1.4585,
        "thermal_conductivity": 1.38,
        "specific_heat": 740.0,
        "dynamic_viscosity": None,
        "source": "Malitson (1965), J. Opt. Soc. Am. 55, 1205; Heraeus data sheet",
    },
    "silicon": {
        "name": "Crystalline Silicon (20 C, 1550 nm)",
        "category": "semiconductor",
        "density": 2329.0,
        "sound_speed": 8433.0,
        "youngs_modulus": 1.30e11,
        "poisson_ratio": 0.28,
        "conductivity": 4.3e-4,
        "refractive_index": 3.4757,
        "thermal_conductivity": 148.0,
        "specific_heat": 700.0,
        "dynamic_viscosity": None,
        "source": "Li (1980), J. Phys. Chem. Ref. Data 9, 561; Hopcroft et al. (2010)",
    },
    "bk7_glass": {
        "name": "Schott N-BK7 Optical Glass (587.6 nm)",
        "category": "dielectric",
        "density": 2510.0,
        "sound_speed": 6000.0,
        "youngs_modulus": 8.20e10,
        "poisson_ratio": 0.206,
        "conductivity": 1.0e-13,
        "refractive_index": 1.5168,
        "thermal_conductivity": 1.114,
        "specific_heat": 858.0,
        "dynamic_viscosity": None,
        "source": "Schott Optical Glass Catalog (N-BK7)",
    },
    "titanium": {
        "name": "Titanium (Grade 5 / Ti-6Al-4V)",
        "category": "metal",
        "density": 4430.0,
        "sound_speed": 6070.0,
        "youngs_modulus": 1.14e11,
        "poisson_ratio": 0.34,
        "conductivity": 5.8e5,
        "refractive_index": None,
        "thermal_conductivity": 6.7,
        "specific_heat": 526.0,
        "dynamic_viscosity": None,
        "source": "ASM Aerospace Specification Metals; MMPDS",
    },
    "concrete": {
        "name": "Structural Concrete (normal weight)",
        "category": "building",
        "density": 2400.0,
        "sound_speed": 3200.0,
        "youngs_modulus": 3.0e10,
        "poisson_ratio": 0.20,
        "conductivity": 1.0e-4,
        "refractive_index": None,
        "thermal_conductivity": 1.4,
        "specific_heat": 880.0,
        "dynamic_viscosity": None,
        "source": "ACI 318 Building Code; CRC Handbook",
    },
}


def get_material(name: str) -> dict[str, Any]:
    """Return a copy of the SI material record for `name` (case-insensitive)."""
    key = name.strip().lower().replace(" ", "_").replace("-", "_")
    if key not in MATERIALS:
        known = ", ".join(sorted(MATERIALS))
        raise KeyError(f"unknown material {name!r}; known: {known}")
    return {"id": key, **MATERIALS[key]}


def list_materials(category: str | None = None) -> list[dict[str, Any]]:
    """Return all registered engineering materials, optionally filtered by category."""
    cat = category.strip().lower() if category else None
    rows: list[dict[str, Any]] = []
    for key in sorted(MATERIALS):
        rec = MATERIALS[key]
        if cat is not None and rec["category"] != cat:
            continue
        rows.append({"id": key, **rec})
    return rows
