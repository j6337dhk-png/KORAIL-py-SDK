from korail_py_sdk.models.records import KorailReserveOption


def standby_class_change(option: KorailReserveOption) -> bool:
    if option == KorailReserveOption.GENERAL_ONLY:
        return False

    if option == KorailReserveOption.GENERAL_FIRST:
        return True

    raise NotImplementedError(
        "Premium-only or premium-first standby is not verified"
    )
