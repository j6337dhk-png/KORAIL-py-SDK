import pytest

from korail_py_sdk.models.records import KorailReserveOption
from korail_py_sdk.services.standby import standby_class_change


def test_general_only():
    assert standby_class_change(
        KorailReserveOption.GENERAL_ONLY
    ) is False


def test_general_first():
    assert standby_class_change(
        KorailReserveOption.GENERAL_FIRST
    ) is True


@pytest.mark.parametrize("option", [
    KorailReserveOption.SPECIAL_FIRST,
])
def test_unverified_premium_standby(option):
    with pytest.raises(NotImplementedError):
        standby_class_change(option)


def test_special_only():
    assert standby_class_change(
        KorailReserveOption.SPECIAL_ONLY
    ) is False
