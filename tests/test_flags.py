from pathlib import Path

import numpy as np
import pytest
from astropy.table import Table

from sdss_semaphore.targeting import (
    BaseTargetingFlags,
    InvalidVersionWarning,
    TargetingFlags,
)


@pytest.fixture
def flags():
    return TargetingFlags()


@pytest.fixture
def mapping(flags):
    return Table.read(Path(flags.MAPPING_PATH) / flags.MAPPING_BASENAME)


def test_set_toggle_and_clear_bits():
    bits = (1, 8, 42, 1_024)
    flags = TargetingFlags()

    for bit in bits:
        flags.set_bit(0, bit)

    assert tuple(np.flatnonzero(flags.as_boolean_array()[0])) == bits
    assert TargetingFlags(flags.array).are_all_bits_set(*bits)

    for bit in bits:
        flags.toggle_bit(0, bit)

    assert not flags.are_any_bits_set(*bits)

    for bit in bits:
        flags.toggle_bit(0, bit)
        flags.clear_bit(0, bit)

    assert not flags.are_any_bits_set(*bits)


def test_carton_attributes_and_counts(flags, mapping):
    row = mapping[0]
    matching_rows = mapping[mapping["carton_pk"] == row["carton_pk"]]

    flags.set_bit_by_carton_pk(0, row["carton_pk"])

    assert flags.are_all_bits_set(*matching_rows["bit"])
    assert flags.in_carton_label(row["label"])
    assert flags.in_carton_name(row["name"])
    assert flags.in_alt_name(row["alt_name"])
    assert flags.in_carton_pk(row["carton_pk"])
    assert flags.in_mapper(row["mapper"])
    assert flags.in_program(row["program"])
    assert flags.in_alt_program(row["alt_program"])

    assert set(flags.get_carton_pk()[0]) == {row["carton_pk"]}
    assert set(flags.get_carton_label()[0]) == {row["label"]}
    assert set(flags.get_carton_name()[0]) == {row["name"]}
    assert set(flags.get_alt_name()[0]) == {row["alt_name"]}
    assert set(flags.get_mapper()[0]) == {row["mapper"]}
    assert set(flags.get_program()[0]) == {row["program"]}
    assert set(flags.get_alt_program()[0]) == {row["alt_program"]}

    assert set(flags.all_mappers) == set(mapping["mapper"])
    assert set(flags.all_programs) == set(mapping["program"])
    assert set(flags.all_alt_programs) == set(mapping["alt_program"])
    assert set(flags.all_carton_names) == set(mapping["name"])
    assert set(flags.all_alt_carton_names) == set(mapping["alt_name"])

    counts = flags.count(skip_empty=True)
    assert counts == {row["label"]: 1}

    counts = flags.count()
    assert counts[row["label"]] == 1
    assert all(count in (0, 1) for count in counts.values())


def test_default_mapping_uses_latest_available_version():
    flags = TargetingFlags()

    assert flags.survey == "sdss5"
    assert flags.version == 4
    assert flags.MAPPING_BASENAME == "sdss5_target_4_with_groups.csv"


@pytest.mark.parametrize(
    ("survey", "expected"),
    [("sdss5", "sdss5"), ("SDSS-V", "sdss5"), ("sdssv", "sdss5")],
)
def test_survey_names_are_normalized(survey, expected):
    assert TargetingFlags(survey=survey).survey == expected


def test_explicit_mapping_version_overrides_environment(monkeypatch):
    monkeypatch.setenv("SDSSC2BV", "1")

    assert TargetingFlags().version == 1
    assert TargetingFlags(sdssc2bv=2).version == 2


def test_invalid_mapping_version_warns_and_raises():
    with pytest.warns(InvalidVersionWarning, match="SDSSC2BV_SDSS5 = -1 is invalid"):
        with pytest.raises(ValueError, match="No mapping exists for survey='sdss5', version=-1"):
            TargetingFlags(sdssc2bv=-1)


class MappingWithoutConfiguration(BaseTargetingFlags):
    pass


@pytest.mark.parametrize(
    ("attribute", "message_name"),
    (("_MAPPING_BASENAME", "_MAPPING_BASENAME"), ("version", "version"), ("_ver_name", "ver_name")),
)
def test_base_mapping_configuration_raises(attribute, message_name):
    with pytest.raises(NotImplementedError, match=f"`{message_name}` must be defined in subclass"):
        getattr(MappingWithoutConfiguration, attribute)


def test_mapping_path_uses_packaged_resource():
    flags = TargetingFlags(sdssc2bv=1)
    mapping_path = Path(flags.MAPPING_PATH) / flags.MAPPING_BASENAME

    assert mapping_path.is_file()
    assert mapping_path.name == "sdss5_target_1_with_groups.csv"
