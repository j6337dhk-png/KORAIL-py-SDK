from korail_py_sdk.models.records import KorailReserveOption


def standby_class_change(option: KorailReserveOption) -> bool:
    if option in {
        KorailReserveOption.GENERAL_ONLY,
        KorailReserveOption.SPECIAL_ONLY,
    }:
        return False

    if option == KorailReserveOption.GENERAL_FIRST:
        return True

    raise NotImplementedError(
        "Premium-first standby is not verified"
    )
