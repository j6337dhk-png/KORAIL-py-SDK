from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from korail_py_sdk.api.facade import ReservationResource
from korail_py_sdk.models import errors as E
from korail_py_sdk.models.records import (
    KorailReserveOption,
    KorailSeatClass,
    KorailReservationJobType,
)


def make_resource():
    client = Mock()
    train = Mock()
    train.has_waiting_list.return_value = True

    client.reserve.return_value = SimpleNamespace(
        str_result="SUCC",
        pnr_no="SYNTHETIC-PNR",
        payable=False,
    )

    client.confirm_standby_hold.return_value = SimpleNamespace(
        str_result="SUCC"
    )

    return client, train, ReservationResource(client)


@pytest.mark.parametrize("option,allow_change", [
    (KorailReserveOption.GENERAL_ONLY, False),
    (KorailReserveOption.GENERAL_FIRST, True),
])
def test_standby_connection(option, allow_change):
    client, train, resource = make_resource()

    hold, confirmation = resource.create_standby(
        train, option=option
    )

    client.reserve.assert_called_once_with(
        train,
        passengers=None,
        seat_class=KorailSeatClass.GENERAL,
        job_type=KorailReservationJobType.STANDBY,
    )

    client.confirm_standby_hold.assert_called_once_with(
        hold,
        allow_seat_class_change=allow_change,
        sms_notify=False,
        phone_no=None,
    )

    assert confirmation.str_result == "SUCC"


def test_standby_unavailable():
    client, train, resource = make_resource()
    train.has_waiting_list.return_value = False

    with pytest.raises(E.KorailProtocolError):
        resource.create_standby(train)

    client.reserve.assert_not_called()


def test_invalid_hold():
    client, train, resource = make_resource()
    client.reserve.return_value.pnr_no = None

    with pytest.raises(E.KorailProtocolError):
        resource.create_standby(train)

    client.confirm_standby_hold.assert_not_called()


def test_confirmation_failure():
    client, train, resource = make_resource()
    client.confirm_standby_hold.return_value.str_result = "FAIL"

    with pytest.raises(E.KorailProtocolError):
        resource.create_standby(train)

    assert client.reserve.call_count == 1
    assert client.confirm_standby_hold.call_count == 1


@pytest.mark.parametrize("option", [
    KorailReserveOption.SPECIAL_FIRST,
])
def test_premium_not_silently_changed(option):
    client, train, resource = make_resource()

    with pytest.raises(NotImplementedError):
        resource.create_standby(train, option=option)

    client.reserve.assert_not_called()
    client.confirm_standby_hold.assert_not_called()


def test_missing_sms_number():
    client, train, resource = make_resource()

    with pytest.raises(ValueError):
        resource.create_standby(train, sms_notify=True)

    client.reserve.assert_not_called()


def test_special_only_standby_connection():
    client, train, resource = make_resource()

    hold, confirmation = resource.create_standby(
        train,
        option=KorailReserveOption.SPECIAL_ONLY,
    )

    client.reserve.assert_called_once_with(
        train,
        passengers=None,
        seat_class=KorailSeatClass.SPECIAL,
        job_type=KorailReservationJobType.STANDBY,
    )

    client.confirm_standby_hold.assert_called_once_with(
        hold,
        allow_seat_class_change=False,
        sms_notify=False,
        phone_no=None,
    )

    assert confirmation.str_result == "SUCC"
