import logging
from collections import defaultdict
from datetime import date, datetime

from flask import Blueprint, abort, redirect, render_template, url_for
from flask_login import current_user, login_required
from flask_pydantic import validate
from pydantic import BaseModel

from sporttracker import Constants
from sporttracker.absence.AbsenceEntity import Absence, get_absence_by_id, get_absences
from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.helpers import DateFormats

LOGGER = logging.getLogger(Constants.APP_NAME)


class AbsenceFormModel(BaseModel):
    type: str
    start_date: str
    end_date: str
    note: str | None = None

    def get_type(self) -> AbsenceType:
        return AbsenceType(self.type)  # type: ignore[call-arg]

    def get_start_date(self) -> date:
        return datetime.strptime(self.start_date, DateFormats.DATE_FORMAT_DATE).date()

    def get_end_date(self) -> date:
        return datetime.strptime(self.end_date, DateFormats.DATE_FORMAT_DATE).date()

    def get_note(self) -> str | None:
        if self.note is None or not self.note.strip():
            return None
        return self.note.strip()


def construct_blueprint():
    absences = Blueprint('absences', __name__, static_folder='static', url_prefix='/absences')

    @absences.route('/', methods=['GET'])
    @login_required
    def listAbsences():
        absencesByYear: dict[int, list[Absence]] = defaultdict(list)
        for absence in get_absences():
            absencesByYear[absence.start_date.year].append(absence)

        return render_template(
            'absence/absences.jinja2',
            absencesByYear=dict(sorted(absencesByYear.items(), reverse=True)),
        )

    @absences.route('/add', methods=['GET'])
    @login_required
    def add():
        today = datetime.now().strftime(DateFormats.DATE_FORMAT_DATE)
        return render_template(
            'absence/absenceForm.jinja2',
            absence=AbsenceFormModel(type=AbsenceType.SICKNESS.name, start_date=today, end_date=today),
            absenceTypes=list(AbsenceType),
        )

    @absences.route('/post', methods=['POST'])
    @login_required
    @validate()
    def addPost(form: AbsenceFormModel):
        __validate_form(form)

        absence = Absence(
            type=form.get_type(),
            start_date=form.get_start_date(),
            end_date=form.get_end_date(),
            note=form.get_note(),
            user_id=current_user.id,
        )
        db.session.add(absence)
        db.session.commit()

        LOGGER.debug(f'Saved new absence: {absence}')
        return redirect(url_for('absences.listAbsences'))

    @absences.route('/edit/<int:absence_id>', methods=['GET'])
    @login_required
    def edit(absence_id: int):
        absence = get_absence_by_id(absence_id)
        if absence is None:
            abort(404)

        form = AbsenceFormModel(
            type=absence.type.name,
            start_date=absence.get_start_date_formatted(),
            end_date=absence.get_end_date_formatted(),
            note=absence.note,
        )
        return render_template(
            'absence/absenceForm.jinja2',
            absence=form,
            absence_id=absence_id,
            absenceTypes=list(AbsenceType),
        )

    @absences.route('/edit/<int:absence_id>', methods=['POST'])
    @login_required
    @validate()
    def editPost(absence_id: int, form: AbsenceFormModel):
        absence = get_absence_by_id(absence_id)
        if absence is None:
            abort(404)

        __validate_form(form)

        absence.type = form.get_type()
        absence.start_date = form.get_start_date()
        absence.end_date = form.get_end_date()
        absence.note = form.get_note()
        db.session.commit()

        LOGGER.debug(f'Updated absence: {absence}')
        return redirect(url_for('absences.listAbsences'))

    @absences.route('/delete/<int:absence_id>', methods=['GET'])
    @login_required
    def delete(absence_id: int):
        absence = get_absence_by_id(absence_id)
        if absence is None:
            abort(404)

        LOGGER.debug(f'Deleted absence: {absence}')
        db.session.delete(absence)
        db.session.commit()

        return redirect(url_for('absences.listAbsences'))

    def __validate_form(form: AbsenceFormModel) -> None:
        if form.type not in AbsenceType.__members__:
            abort(400)

        if form.get_end_date() < form.get_start_date():
            abort(400)

    return absences
