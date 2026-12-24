import logging
from datetime import date, datetime
from statistics import mean

import flask_babel
from babel.dates import get_month_names
from dateutil.relativedelta import relativedelta
from flask import Blueprint, abort, jsonify, redirect, render_template, url_for
from flask_babel import format_datetime
from flask_login import current_user, login_required

from sporttracker import Constants
from sporttracker.absence.AbsenceMonthEntry import get_absence_entries_by_year_and_month
from sporttracker.equipment.EquipmentService import EquipmentService
from sporttracker.equipment.presets.EquipmentPresetService import EquipmentPresetService
from sporttracker.maintenance.MaintenanceEventInstanceEntity import (
    get_maintenance_events_by_year_and_month_by_type,
)
from sporttracker.monthGoal.MonthGoalService import MonthGoalService
from sporttracker.notification.NotificationService import NotificationService
from sporttracker.plannedTour.PlannedTourService import PlannedTourService
from sporttracker.quickFilter.QuickFilterStateEntity import QuickFilterState, get_quick_filter_state_by_user
from sporttracker.user.CustomWorkoutFieldEntity import get_custom_fields_by_workout_type_with_values
from sporttracker.user.ParticipantEntity import get_participants
from sporttracker.workout.heartRate.HeartRateService import HeartRateService
from sporttracker.workout.MonthModel import MonthModel, build_month_list_items
from sporttracker.workout.WorkoutEntity import (
    Workout,
    get_workout_names_by_type,
    get_workouts_by_year_and_month_by_type,
)
from sporttracker.workout.WorkoutModel import DistanceWorkoutModel, FitnessWorkoutModel
from sporttracker.workout.WorkoutService import WorkoutService
from sporttracker.workout.WorkoutType import WorkoutType

LOGGER = logging.getLogger(Constants.APP_NAME)


def construct_blueprint(notification_service: NotificationService):
    workouts = Blueprint('workouts', __name__, static_folder='static', url_prefix='/workouts')

    @workouts.route('/', defaults={'year': None, 'month': None}, methods=['GET'])
    @workouts.route('/<int:year>/<int:month>', methods=['GET'])
    @login_required
    def listWorkouts(year: int, month: int):
        notification_service.on_workout_overview_opened(current_user.id)

        if year is None or month is None:
            now = datetime.now().date()
            return redirect(url_for('workouts.listWorkouts', year=now.year, month=now.month))
        else:
            monthRightSideDate = date(year=year, month=month, day=1)

        quickFilterState = get_quick_filter_state_by_user(current_user.id)

        monthRightSide = __get_month_model(monthRightSideDate, quickFilterState)

        monthLeftSideDate = monthRightSideDate - relativedelta(months=1)
        monthLeftSide = __get_month_model(
            monthLeftSideDate,
            quickFilterState,
        )

        nextMonthDate = monthRightSideDate + relativedelta(months=1)

        return render_template(
            'workout/workouts.jinja2',
            monthLeftSide=monthLeftSide,
            monthRightSide=monthRightSide,
            previousMonthDate=monthLeftSideDate,
            nextMonthDate=nextMonthDate,
            currentMonthDate=datetime.now().date(),
            quickFilterState=quickFilterState,
            year=year,
            month=month,
            availableYears=WorkoutService.get_available_years(current_user.id) or [datetime.now().year],
            monthNames=list(get_month_names(width='wide', locale=flask_babel.get_locale()).values()),
        )

    @workouts.route('/add', methods=['GET'])
    @login_required
    def add():
        return render_template(
            'workout/workoutChooser.jinja2',
        )

    @workouts.route('/add/<string:workout_type>', methods=['GET'])
    @login_required
    def addType(workout_type: str):
        workoutType = WorkoutType(workout_type)  # type: ignore[call-arg]

        return render_template(
            f'workout/workout{workout_type.capitalize()}Form.jinja2',
            customFields=get_custom_fields_by_workout_type_with_values(workoutType),
            participants=get_participants(),
            workoutNames=get_workout_names_by_type(workoutType),
            plannedTours=PlannedTourService.get_planned_tours([workoutType]),
            equipmentGroups=EquipmentService.get_selection_groups_by_workout_type(workoutType, current_user.id),
            equipmentPresets=EquipmentPresetService.get_all_by_workout_type(workoutType, current_user.id),
        )

    @workouts.route('/heartRateData/<int:workout_id>', methods=['GET'])
    @login_required
    def getHeartRateData(workout_id: int):
        workout = Workout.query.filter(Workout.user_id == current_user.id).filter(Workout.id == workout_id).first()

        if workout is None:
            abort(404)

        heartRateData = HeartRateService.get_heart_rate_data(workout_id)

        timestamps = []
        values = []
        for row in heartRateData:
            timestamps.append(row.timestamp.isoformat())
            values.append(row.bpm)

        return jsonify(
            {
                'startTime': workout.start_time.isoformat(),
                'timestamps': timestamps,
                'values': values,
                'min': f'{min(values)} bpm',
                'max': f'{max(values)} bpm',
                'average': f'{int(mean(values))} bpm',
            }
        )

    return workouts


def __get_month_model(
    monthDate: date,
    quickFilterState: QuickFilterState,
) -> MonthModel:
    workouts = get_workouts_by_year_and_month_by_type(
        monthDate.year,
        monthDate.month,
        quickFilterState.get_active_workout_types(),
    )

    workoutModels: list[DistanceWorkoutModel | FitnessWorkoutModel] = []
    for workout in workouts:
        if workout.type in WorkoutType.get_distance_workout_types():
            workoutModels.append(DistanceWorkoutModel.create_from_workout(workout))
        elif workout.type in WorkoutType.get_fitness_workout_types():
            workoutModels.append(FitnessWorkoutModel.create_from_workout(workout))

    maintenanceEvents = get_maintenance_events_by_year_and_month_by_type(
        monthDate.year, monthDate.month, quickFilterState.get_active_workout_types()
    )

    absenceEntries = get_absence_entries_by_year_and_month(monthDate.year, monthDate.month)

    entries = workoutModels + maintenanceEvents + absenceEntries
    entries.sort(key=lambda entry: entry.get_date_time(), reverse=True)

    items = build_month_list_items(entries)

    return MonthModel(
        format_datetime(monthDate, format='MMMM yyyy'),
        items,
        MonthGoalService.get_goal_summaries_by_year_and_month_and_types(
            monthDate.year,
            monthDate.month,
            quickFilterState.get_active_workout_types(),
            current_user.id,
        ),
    )
