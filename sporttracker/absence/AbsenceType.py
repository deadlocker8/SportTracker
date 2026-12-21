import enum

from flask_babel import gettext


class AbsenceType(enum.Enum):
    SICKNESS = 'SICKNESS', 'medical_services'
    VACATION = 'VACATION', 'travel'

    icon: str

    def __new__(
        cls,
        name: str,
        icon: str,
    ):
        member = object.__new__(cls)
        member._value_ = name
        member.icon = icon
        return member

    def get_localized_name(self) -> str:
        # must be done this way to include translations in *.po and *.mo file
        if self == self.SICKNESS:
            return gettext('Sickness')
        elif self == self.VACATION:
            return gettext('Vacation')

        raise ValueError(f'Could not get localized name for unsupported AbsenceType: {self}')
