from datetime import date

from flask_login import current_user
from sqlalchemy import Date, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.helpers import DateFormats


class Absence(db.Model):  # type: ignore[name-defined]
    __tablename__ = 'absence'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    type = db.Column(db.Enum(AbsenceType), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)  # inclusive
    note: Mapped[str | None] = mapped_column(String, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)

    def get_start_date_formatted(self) -> str:
        return self.start_date.strftime(DateFormats.DATE_FORMAT_DATE)

    def get_end_date_formatted(self) -> str:
        return self.end_date.strftime(DateFormats.DATE_FORMAT_DATE)

    def get_number_of_days(self) -> int:
        return (self.end_date - self.start_date).days + 1

    def contains_date(self, day: date) -> bool:
        return self.start_date <= day <= self.end_date

    def __repr__(self):
        return (
            f'Absence('
            f'id: {self.id}, '
            f'type: {self.type}, '
            f'start_date: {self.start_date}, '
            f'end_date: {self.end_date}, '
            f'note: {self.note}, '
            f'user_id: {self.user_id})'
        )


def get_absence_by_id(absence_id: int) -> Absence | None:
    return Absence.query.filter(Absence.user_id == current_user.id).filter(Absence.id == absence_id).first()


def get_absences() -> list[Absence]:
    return (
        Absence.query.filter(Absence.user_id == current_user.id)
        .order_by(Absence.start_date.desc(), Absence.end_date.desc())
        .all()
    )


def get_absences_by_date_range(startDate: date, endDate: date) -> list[Absence]:
    """
    Returns all absences that overlap the given date range (both dates inclusive).
    """
    return (
        Absence.query.filter(Absence.user_id == current_user.id)
        .filter(Absence.start_date <= endDate)
        .filter(Absence.end_date >= startDate)
        .order_by(Absence.start_date.asc(), Absence.end_date.asc())
        .all()
    )
