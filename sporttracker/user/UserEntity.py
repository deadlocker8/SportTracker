import enum

from flask_babel import gettext
from flask_bcrypt import Bcrypt
from flask_login import UserMixin, current_user
from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.equipment.EquipmentFilterStateEntity import EquipmentFilterState
from sporttracker.maintenance.MaintenanceFilterStateEntity import MaintenanceFilterState
from sporttracker.notification.NotificationSettingsEntity import NotificationSettings
from sporttracker.notification.provider.NotificationProviderType import NotificationProviderType
from sporttracker.notification.provider.NtfySettingsEntity import NtfySettings
from sporttracker.plannedTour.PlannedTourFilterStateEntity import PlannedTourFilterState
from sporttracker.quickFilter.QuickFilterStateEntity import QuickFilterState
from sporttracker.tileHunting.TileHuntingFilterStateEntity import TileHuntingFilterState


class Language(enum.Enum):
    ENGLISH = 'ENGLISH', 'en', 'English'
    GERMAN = 'GERMAN', 'de', 'Deutsch'

    shortCode: str
    localized_name: str

    def __new__(cls, name: str, shortCode: str, localized_name: str):
        member = object.__new__(cls)
        member._value_ = name
        member.shortCode = shortCode
        member.localized_name = localized_name
        return member


class User(UserMixin, db.Model):  # type: ignore[name-defined]
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    isAdmin: Mapped[bool] = mapped_column(Boolean, nullable=False)
    language = db.Column(db.Enum(Language))
    workouts = db.relationship('Workout', backref='user', lazy=True, passive_deletes=True)
    customFields = db.relationship('CustomWorkoutField', backref='user', lazy=True, passive_deletes=True)
    distance_workout_info_items = db.relationship(
        'DistanceWorkoutInfoItem', backref='user', lazy=True, passive_deletes=True
    )
    isTileHuntingActivated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    isTileHuntingAccessActivated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    tileHuntingShareCode: Mapped[str] = mapped_column(String, nullable=True)
    isTileHuntingShowPlannedTilesActivated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    annualAchievementsReminderYear: Mapped[int] = mapped_column(Integer, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=True)  # cm
    isMonthGoalAdaptedToSickness: Mapped[bool] = mapped_column(Boolean, nullable=False)
    isMonthGoalAdaptedToVacation: Mapped[bool] = mapped_column(Boolean, nullable=False)

    def __repr__(self):
        return (
            f'User('
            f'id: {self.id}, '
            f'username: {self.username}, '
            f'isAdmin: {self.isAdmin}, '
            f'language: {self.language}, '
            f'isTileHuntingActivated: {self.isTileHuntingActivated}, '
            f'isTileHuntingAccessActivated: {self.isTileHuntingAccessActivated}, '
            f'tileHuntingShareCode: {self.tileHuntingShareCode}, '
            f'isTileHuntingShowPlannedTilesActivated: {self.isTileHuntingShowPlannedTilesActivated}, '
            f'annualAchievementsReminderYear: {self.annualAchievementsReminderYear}, '
            f'height: {self.height}, '
            f'isMonthGoalAdaptedToSickness: {self.isMonthGoalAdaptedToSickness}, '
            f'isMonthGoalAdaptedToVacation: {self.isMonthGoalAdaptedToVacation}, '
            ')'
        )

    def get_ntfy_settings(self) -> NtfySettings | None:
        return NtfySettings.query.filter(NtfySettings.user_id == self.id).first()

    def get_absence_types_for_month_goal_reduction(self) -> list[AbsenceType]:
        absenceTypes = []
        if self.isMonthGoalAdaptedToSickness:
            absenceTypes.append(AbsenceType.SICKNESS)
        if self.isMonthGoalAdaptedToVacation:
            absenceTypes.append(AbsenceType.VACATION)
        return absenceTypes


class DistanceWorkoutInfoItemType(enum.Enum):
    DISTANCE = 'DISTANCE'
    DURATION = 'DURATION'
    SPEED = 'SPEED'
    AVERAGE_HEART_RATE = 'AVERAGE_HEART_RATE'
    ELEVATION_SUM = 'ELEVATION_SUM'

    def get_localized_name(self) -> str:
        if self == self.DISTANCE:
            return gettext('Distance')
        elif self == self.DURATION:
            return gettext('Duration')
        elif self == self.SPEED:
            return gettext('Average Speed')
        elif self == self.AVERAGE_HEART_RATE:
            return gettext('Average Heart Rate')
        elif self == self.ELEVATION_SUM:
            return gettext('Elevation Sum')

        raise ValueError(f'Could not get localized name for unsupported DistanceWorkoutInfoItemType: {self}')


class DistanceWorkoutInfoItem(db.Model):  # type: ignore[name-defined]
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    type = db.Column(db.Enum(DistanceWorkoutInfoItemType))
    is_activated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)


def create_user(username: str, password: str, isAdmin: bool, language: Language, currentYear: int) -> User:
    user = User(
        username=username,
        password=Bcrypt().generate_password_hash(password).decode('utf-8'),
        isAdmin=isAdmin,
        language=language,
        isTileHuntingActivated=True,
        isTileHuntingAccessActivated=False,
        tileHuntingShareCode=None,
        isTileHuntingShowPlannedTilesActivated=True,
        annualAchievementsReminderYear=currentYear,
        height=None,
        isMonthGoalAdaptedToSickness=False,
        isMonthGoalAdaptedToVacation=False,
    )
    db.session.add(user)
    db.session.commit()

    for itemType in DistanceWorkoutInfoItemType:
        distanceWorkoutInfoItem = DistanceWorkoutInfoItem(type=itemType, is_activated=True, user_id=user.id)
        db.session.add(distanceWorkoutInfoItem)
    db.session.commit()

    maintenanceFilterState = MaintenanceFilterState(user_id=user.id)
    maintenanceFilterState.reset()
    db.session.add(maintenanceFilterState)
    db.session.commit()

    plannedTourFilterState = PlannedTourFilterState(user_id=user.id)
    plannedTourFilterState.reset()
    db.session.add(plannedTourFilterState)
    db.session.commit()

    quickFilterState = QuickFilterState(user_id=user.id)
    quickFilterState.reset([])
    db.session.add(quickFilterState)
    db.session.commit()

    tileHuntingFilterState = TileHuntingFilterState(user_id=user.id)
    tileHuntingFilterState.reset()
    db.session.add(tileHuntingFilterState)
    db.session.commit()

    equipmentFilterState = EquipmentFilterState(user_id=user.id)
    equipmentFilterState.reset()
    db.session.add(equipmentFilterState)
    db.session.commit()

    for providerType in NotificationProviderType:
        notificationSettings = NotificationSettings(
            provider_type=providerType, is_active=False, notification_types={}, user_id=user.id
        )
        db.session.add(notificationSettings)
        notificationSettings.update_missing_values()
        db.session.commit()

    return user


def get_user_by_id(identifier: int) -> User:
    return User.query.filter(User.id == identifier).first()


def get_users_by_ids(ids: list[int]) -> list[User]:
    return User.query.filter(User.id.in_(ids)).all()


def get_all_users_except_self_and_admin() -> list[User]:
    return User.query.filter(User.id != current_user.id).filter(User.isAdmin.is_(False)).all()


def get_user_by_tile_hunting_shared_code(share_code: str) -> User | None:
    return User.query.filter(User.tileHuntingShareCode == share_code).first()
