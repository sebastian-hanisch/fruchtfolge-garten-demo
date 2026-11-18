"""Presets: gültige Werte, Hilfetexte, Standard-Preset = Standardeinstellungen, Schlüssel gedeckt, jedes Preset einzigartig."""

import ffg_constants as C
import ffg_model as MD
import ffg_presets as P


def test_every_preset_has_help():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    assert all(C.PRESET_HELP[n] for n in C.PRESETS)


def test_preset_keys_are_known_settings():
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name


def test_preset_values_are_inside_the_slider_bounds():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            assert spec.lo <= value <= spec.hi, (name, key, value)


def test_default_preset_changes_nothing():
    assert C.PRESETS["Standard (4 Beete, 12 Jahre)"] == {}


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_defaults_inside_bounds():
    for key, spec in P.SETTING_SPECS.items():
        assert spec.lo <= spec.default <= spec.hi, key


def test_no_two_presets_set_the_same_values():
    seen = {}
    for name, preset in C.PRESETS.items():
        full = tuple(sorted({spec.url_param: preset.get(spec.url_param, spec.default) for spec in P.SETTING_SPECS.values()}.items()))
        assert full not in seen, (name, seen.get(full))
        seen[full] = name


def test_garden_from_settings_uses_the_merkblatt_pauses():
    g = MD.garden_from_settings(4, 12, 1.0, 0.5, C.PAUSE_LOWER, 4)
    assert g.pauses == C.PAUSE_LOW and g == MD.Garden()
    g_hi = MD.garden_from_settings(4, 12, 1.0, 0.5, C.PAUSE_UPPER, 5)
    assert g_hi.pauses == C.PAUSE_HIGH
    assert MD.garden_from_settings(4, 12, 1.0, 0.5, C.PAUSE_LOWER, 7).pauses[0] == 7  # der Kohl-Regler gilt für beide Fassungen
