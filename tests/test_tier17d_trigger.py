"""Tier 17d.3 trigger scenarios, in 17d's vocabulary (CLAUDE.md, rule 4), written after the code they exercise.

17d's tree level has no quark mixing and no flavour symmetry. Neither the first row of the CKM matrix nor the
baryon octet's mass relation can be stated there, so these two scenarios name the calculators that state them:
the first row's sum against unity in σ, and the octet's residual against its model error. On main, where
physics/fields/standard_model/ckm.py and octet.py do not exist, this module fails to import.
"""

from physics.fields.standard_model import ckm, octet


def test_the_first_row_of_the_ckm_matrix_is_stated_against_unity_in_sigma():
    deficit = ckm.first_row_deficit_in_sigma()
    assert 2.0 < deficit < 2.5  # the first row falls short of unity by about 2.2 σ on the PDG's elements


def test_the_octet_relation_is_stated_with_its_residual_and_its_model_error():
    residual = octet.gmo_residual()
    assert residual.model_error > 0.0
    assert abs(residual.value) < 2.0 * residual.model_error  # inside two labelled model errors
