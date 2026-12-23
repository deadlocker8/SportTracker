import logging
import uuid
from typing import Any

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, url_for
from flask_babel import gettext
from flask_bcrypt import Bcrypt
from flask_login import current_user, fresh_login_required, login_required
from flask_pydantic import validate
from pydantic import BaseModel, ConfigDict, field_validator
from TheCodeLabs_BaseUtils.NtfyHelper import NtfyHelper

from sporttracker import Constants
from sporttracker.Constants import MIN_PASSWORD_LENGTH
from sporttracker.db import db
from sporttracker.maintenance.MaintenanceEntity import Maintenance
from sporttracker.maintenance.MaintenanceFilterStateEntity import get_maintenance_filter_state_by_user
from sporttracker.notification.NotificationSettingsEntity import (
    NotificationSettings,
    get_notification_settings_by_id,
    get_notification_settings_by_user_by_provider_type,
)
from sporttracker.notification.NotificationType import NotificationType
from sporttracker.notification.provider.NotificationProviderType import NotificationProviderType
from sporttracker.notification.provider.NtfySettingsEntity import NtfySettings
from sporttracker.user.CustomWorkoutFieldEntity import (
    RESERVED_FIELD_NAMES,
    CustomWorkoutField,
    CustomWorkoutFieldType,
    get_custom_fields_grouped_by_distance_workout_types_with_values,
)
from sporttracker.user.ParticipantEntity import Participant, get_participants
from sporttracker.user.UserEntity import (
    DistanceWorkoutInfoItem,
    DistanceWorkoutInfoItemType,
    Language,
    User,
)
from sporttracker.workout.WorkoutType import WorkoutType

LOGGER = logging.getLogger(Constants.APP_NAME)


class EditSelfUserFormModel(BaseModel):
    password: str


class EditSelfLanguageFormModel(BaseModel):
    language: str


class EditSelfTileHuntingFormModel(BaseModel):
    isTileHuntingActivated: bool | None = None
    isTileHuntingAccessActivated: bool | None = None
    isTileHuntingShowPlannedTilesActivated: bool | None = None


class EditSelfMonthGoalsFormModel(BaseModel):
    isMonthGoalAdaptedToSickness: bool | None = None
    isMonthGoalAdaptedToVacation: bool | None = None


class EditSelfBodyHeightFormModel(BaseModel):
    height: str | None = None  # cm

    @field_validator('height', mode='before')
    def emptyToNone(cls, value: str, info) -> str | None:
        if isinstance(value, str):
            value = value.strip()
        if value == '':
            return None
        return value


class EditDistanceWorkoutInfoItemsModel(BaseModel):
    model_config = ConfigDict(
        extra='allow',
    )


class EditNotificationsSettingsModel(BaseModel):
    model_config = ConfigDict(
        extra='allow',
    )


class CustomWorkoutFieldFormModel(BaseModel):
    name: str
    type: str
    workout_type: str
    is_required: bool = False

    @field_validator(
        *[
            'is_required',
        ],
        mode='before',
    )
    def customFieldCheck(cls, value: str, info) -> str | None:
        if isinstance(value, str):
            value = value.strip()
        if value == '':
            return None
        return value


class ParticipantFormModel(BaseModel):
    name: str

    @field_validator('name', mode='before')
    @classmethod
    def name_strip(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.strip()
        return v


class EditNtfySettingsModel(BaseModel):
    is_active: bool | None = None
    ntfy_url: str | None = None
    ntfy_topic: str | None = None
    ntfy_username: str | None = None
    ntfy_password: str | None = None


def construct_blueprint():
    settings = Blueprint('settings', __name__, static_folder='static', url_prefix='/settings')

    @settings.route('/settings', methods=['GET'])
    @login_required
    def settingsShow():
        return render_template(
            'settings/settings.jinja2',
            userLanguage=current_user.language.name,
            customFieldsByWorkoutType=get_custom_fields_grouped_by_distance_workout_types_with_values(),
            participants=get_participants(),
            infoItems=__get_info_items(),
            tileRenderUrl=__get_tile_render_url(),
            ntfySettings=__get_ntfy_settings(),
            allNotificationSettings=__get_all_notification_settings(),
        )

    @settings.route('/editSelfPost', methods=['POST'])
    @fresh_login_required
    @validate()
    def editSelfPost(form: EditSelfUserFormModel):
        user = User.query.filter(User.id == current_user.id).first()

        if user is None:
            abort(404)

        password = form.password.strip()

        if not password:
            return render_template(
                'settings/settings.jinja2',
                errorMessage=gettext('Password must not be empty'),
                userLanguage=current_user.language.name,
                customFieldsByWorkoutType=get_custom_fields_grouped_by_distance_workout_types_with_values(),
                participants=get_participants(),
                infoItems=__get_info_items(),
                tileRenderUrl=__get_tile_render_url(),
                ntfySettings=__get_ntfy_settings(),
                allNotificationSettings=__get_all_notification_settings(),
            )

        if len(password) < MIN_PASSWORD_LENGTH:
            return render_template(
                'settings/settings.jinja2',
                errorMessage=gettext('Password must be at least {0} characters long').format(MIN_PASSWORD_LENGTH),
                userLanguage=current_user.language.name,
                customFieldsByWorkoutType=get_custom_fields_grouped_by_distance_workout_types_with_values(),
                participants=get_participants(),
                infoItems=__get_info_items(),
                tileRenderUrl=__get_tile_render_url(),
                ntfySettings=__get_ntfy_settings(),
                allNotificationSettings=__get_all_notification_settings(),
            )

        user.password = Bcrypt().generate_password_hash(password).decode('utf-8')

        LOGGER.debug(f'Updated own user: {user.username}')
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/editSelfLanguagePost', methods=['POST'])
    @login_required
    @validate()
    def editSelfLanguagePost(form: EditSelfLanguageFormModel):
        user = User.query.filter(User.id == current_user.id).first()

        if user is None:
            abort(404)

        user.language = Language(form.language)  # type: ignore[call-arg]

        LOGGER.debug(f'Updated language for user: {user.username} to {form.language}')
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/editSelfTileHunting', methods=['POST'])
    @login_required
    @validate()
    def editSelfTileHunting(form: EditSelfTileHuntingFormModel):
        user = User.query.filter(User.id == current_user.id).first()

        if user is None:
            abort(404)

        user.isTileHuntingActivated = bool(form.isTileHuntingActivated)
        user.isTileHuntingAccessActivated = bool(form.isTileHuntingAccessActivated)
        user.isTileHuntingShowPlannedTilesActivated = bool(form.isTileHuntingShowPlannedTilesActivated)

        if user.isTileHuntingAccessActivated:
            if user.tileHuntingShareCode is None:
                user.tileHuntingShareCode = uuid.uuid4().hex
        else:
            user.tileHuntingShareCode = None

        LOGGER.debug(
            f'Updated tile hunting settings for user: {user.username} to '
            f'"isTileHuntingActivated": {bool(form.isTileHuntingActivated)}, '
            f'"isTileHuntingAccessActivated": {bool(form.isTileHuntingAccessActivated)}, '
            f'"tileHuntingShareCode": {user.tileHuntingShareCode}, '
            f'"isTileHuntingShowPlannedTilesActivated": {bool(user.isTileHuntingShowPlannedTilesActivated)}'
        )
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/editSelfMonthGoals', methods=['POST'])
    @login_required
    @validate()
    def editSelfMonthGoals(form: EditSelfMonthGoalsFormModel):
        user = User.query.filter(User.id == current_user.id).first()

        if user is None:
            abort(404)

        user.isMonthGoalAdaptedToSickness = bool(form.isMonthGoalAdaptedToSickness)
        user.isMonthGoalAdaptedToVacation = bool(form.isMonthGoalAdaptedToVacation)

        LOGGER.debug(
            f'Updated month goal settings for user: {user.username} to '
            f'"isMonthGoalAdaptedToSickness": {user.isMonthGoalAdaptedToSickness}, '
            f'"isMonthGoalAdaptedToVacation": {user.isMonthGoalAdaptedToVacation}'
        )
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/editSelfBodyHeight', methods=['POST'])
    @login_required
    @validate()
    def editSelfBodyHeight(form: EditSelfBodyHeightFormModel):
        user = User.query.filter(User.id == current_user.id).first()

        if user is None:
            abort(404)

        user.height = int(form.height) if form.height else None

        LOGGER.debug(f'Updated body height settings for user: {user.username} to "height": {user.height}')
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/editDistanceWorkoutInfoItems', methods=['POST'])
    @login_required
    @validate()
    def editDistanceWorkoutInfoItems(form: EditDistanceWorkoutInfoItemsModel):
        user = User.query.filter(User.id == current_user.id).first()

        if user is None:
            abort(404)

        for itemType in DistanceWorkoutInfoItemType:
            distanceWorkoutInfoItem = (
                DistanceWorkoutInfoItem.query.filter(DistanceWorkoutInfoItem.user_id == current_user.id)
                .filter(DistanceWorkoutInfoItem.type == itemType)
                .first()
            )

            if form.model_extra is None:
                abort(400)

            for itemName, itemValue in form.model_extra.items():
                if itemType.name == itemName:
                    distanceWorkoutInfoItem.is_activated = itemValue.strip().lower() == 'on'
                    break
            else:
                distanceWorkoutInfoItem.is_activated = False

        db.session.commit()

        LOGGER.debug(f'Updated workout info items for user: {user.username}')

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/customFields/add/<string:workout_type>', methods=['GET'])
    @login_required
    def customFieldsAdd(workout_type: str):
        workoutType = WorkoutType(workout_type)  # type: ignore[call-arg]
        return render_template('settings/customFieldsForm.jinja2', workoutType=workoutType)

    @settings.route('/customFields/post', methods=['POST'])
    @login_required
    @validate()
    def customFieldsAddPost(form: CustomWorkoutFieldFormModel):
        if not __is_allowed_custom_field_name(form):
            return redirect(url_for('settings.customFieldsAdd', workout_type=form.workout_type))

        customWorkoutField = CustomWorkoutField(
            name=form.name,
            type=CustomWorkoutFieldType(form.type),  # type: ignore[call-arg]
            workout_type=WorkoutType(form.workout_type),  # type: ignore[call-arg]
            is_required=form.is_required,
            user_id=current_user.id,
        )
        LOGGER.debug(f'Saved new custom field: {customWorkoutField}')
        db.session.add(customWorkoutField)
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/customFields/edit/<int:field_id>', methods=['GET'])
    @login_required
    def customFieldsEdit(field_id: int):
        field: CustomWorkoutField | None = (
            CustomWorkoutField.query.join(User)
            .filter(User.username == current_user.username)
            .filter(CustomWorkoutField.id == field_id)
            .first()
        )

        if field is None:
            abort(404)

        fieldModel = CustomWorkoutFieldFormModel(
            name=field.name,  # type: ignore[arg-type]
            type=field.type,
            workout_type=field.workout_type.name,
            is_required=field.is_required,
        )

        return render_template('settings/customFieldsForm.jinja2', field=fieldModel, field_id=field_id)

    @settings.route('/customFields/edit/<int:field_id>', methods=['POST'])
    @login_required
    @validate()
    def customFieldsEditPost(field_id: int, form: CustomWorkoutFieldFormModel):
        field: CustomWorkoutField | None = (
            CustomWorkoutField.query.join(User)
            .filter(User.username == current_user.username)
            .filter(CustomWorkoutField.id == field_id)
            .first()
        )

        if field is None:
            abort(404)

        if field.name != form.name:
            if not __is_allowed_custom_field_name(form):
                return redirect(url_for('settings.customFieldsEdit', field_id=field_id))

        field.name = form.name  # type: ignore[assignment]
        field.type = form.type
        field.workout_type = form.workout_type
        field.is_required = form.is_required

        LOGGER.debug(f'Updated custom field: {field}')
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/customFields/delete/<int:field_id>', methods=['GET'])
    @login_required
    def customFieldsDelete(field_id: int):
        field: CustomWorkoutField | None = (
            CustomWorkoutField.query.join(User)
            .filter(User.username == current_user.username)
            .filter(CustomWorkoutField.id == field_id)
            .first()
        )

        if field is None:
            abort(404)

        linkedMaintenances = (
            Maintenance.query.filter(Maintenance.user_id == current_user.id)
            .filter(Maintenance.custom_workout_field_id == field_id)
            .all()
        )

        for linkedMaintenance in linkedMaintenances:
            linkedMaintenance.custom_workout_field_id = None
            linkedMaintenance.custom_workout_field_value = None

            LOGGER.debug(f'Removed link to custom field: {field.id} from maintenance: {linkedMaintenance.id}')
            db.session.commit()

        maintenanceFilterState = get_maintenance_filter_state_by_user(current_user.id)
        if maintenanceFilterState.custom_workout_field_id == field_id:
            maintenanceFilterState.reset()
            db.session.commit()

        LOGGER.debug(f'Deleted custom field: {field}')
        db.session.delete(field)
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/participants/add', methods=['GET'])
    @login_required
    def participantsAdd():
        return render_template('settings/participantsForm.jinja2')

    @settings.route('/participants/post', methods=['POST'])
    @login_required
    @validate()
    def participantsAddPost(form: ParticipantFormModel):
        if not __is_allowed_participant_name(form):
            return redirect(url_for('settings.participantsAdd'))

        participant = Participant(name=form.name, user_id=current_user.id)
        LOGGER.debug(f'Saved new participant: {participant}')
        db.session.add(participant)
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/participants/edit/<int:participant_id>', methods=['GET'])
    @login_required
    def participantsEdit(participant_id: int):
        participant: Participant | None = (
            Participant.query.join(User)
            .filter(User.username == current_user.username)
            .filter(Participant.id == participant_id)
            .first()
        )

        if participant is None:
            abort(404)

        participantModel = ParticipantFormModel(name=participant.name)  # type: ignore[arg-type]

        return render_template(
            'settings/participantsForm.jinja2',
            participant=participantModel,
            participant_id=participant_id,
        )

    @settings.route('/participants/edit/<int:participant_id>', methods=['POST'])
    @login_required
    @validate()
    def participantsEditPost(participant_id: int, form: ParticipantFormModel):
        participant: Participant | None = (
            Participant.query.join(User)
            .filter(User.username == current_user.username)
            .filter(Participant.id == participant_id)
            .first()
        )

        if participant is None:
            abort(404)

        if participant.name != form.name:
            if not __is_allowed_participant_name(form):
                return redirect(url_for('settings.participantsEdit', participant_id=participant_id))

        participant.name = form.name  # type: ignore[assignment]

        LOGGER.debug(f'Updated participant: {participant}')
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/participants/delete/<int:participant_id>', methods=['GET'])
    @login_required
    def participantsDelete(participant_id: int):
        participant: Participant | None = (
            Participant.query.join(User)
            .filter(User.username == current_user.username)
            .filter(Participant.id == participant_id)
            .first()
        )

        if participant is None:
            abort(404)

        LOGGER.debug(f'Deleted participant: {participant}')
        db.session.delete(participant)
        db.session.commit()

        return redirect(url_for('settings.settingsShow'))

    @settings.route('/editNtfySettings', methods=['POST'])
    @login_required
    @validate()
    def editNtfySettings(form: EditNtfySettingsModel):
        user = User.query.filter(User.id == current_user.id).first()

        if user is None:
            abort(404)

        existingNtfySettings = user.get_ntfy_settings()

        if not bool(form.is_active):
            if existingNtfySettings is not None:
                db.session.delete(existingNtfySettings)
                db.session.commit()

                LOGGER.debug(f'Removed ntfy settings for user: {user.username}')
                __update_ntfy_active_status(False)

                return jsonify({'ntfyErrorMessage': None})

        validations = [
            (form.ntfy_url, gettext('Ntfy Server URL')),
            (form.ntfy_topic, gettext('Ntfy Topic Name')),
            (form.ntfy_username, gettext('Username')),
            (form.ntfy_password, gettext('Password')),
        ]

        for validation in validations:
            value, name = validation
            if value is None or value.strip() == '':
                __update_ntfy_active_status(False)

                return jsonify({'ntfyErrorMessage': gettext('Ntfy Settings: {0} must not be empty').format(name)})

        if existingNtfySettings is None:
            existingNtfySettings = NtfySettings()

        existingNtfySettings.username = form.ntfy_username
        existingNtfySettings.password = form.ntfy_password
        existingNtfySettings.server_url = form.ntfy_url
        existingNtfySettings.topic = form.ntfy_topic
        existingNtfySettings.user_id = current_user.id
        db.session.add(existingNtfySettings)
        db.session.commit()

        LOGGER.debug(f'Updated ntfy settings for user: {user.username}')

        __update_ntfy_active_status(True)

        return jsonify({'ntfyErrorMessage': None})

    def __update_ntfy_active_status(new_status: bool) -> None:
        notificationSettings = get_notification_settings_by_user_by_provider_type(
            current_user.id, NotificationProviderType.NTFY
        )
        notificationSettings.is_active = new_status
        LOGGER.debug(
            f'Updated notification settings of type "{NotificationProviderType.NTFY.name}" for user: '
            f'{current_user.username} to "is_active": {new_status}'
        )
        db.session.commit()

    @settings.route('/testNtfyNotifications', methods=['POST'])
    @login_required
    @validate()
    def testNtfyNotifications(form: EditNtfySettingsModel):
        validations = [
            (form.ntfy_url, gettext('Ntfy Server URL')),
            (form.ntfy_topic, gettext('Ntfy Topic Name')),
            (form.ntfy_username, gettext('Username')),
            (form.ntfy_password, gettext('Password')),
        ]

        for validation in validations:
            value, name = validation
            if value is None or value.strip() == '':
                return jsonify({'message': gettext('Ntfy Settings: {0} must not be empty').format(name)}), 400

        try:
            NtfyHelper.send_message(
                userName=form.ntfy_username,
                password=form.ntfy_password,
                baseUrl=form.ntfy_url,
                topicName=form.ntfy_topic,
                message=gettext('SportTracker: Test notification'),
                tags=['bell'],
            )

            LOGGER.debug(f'Sent ntfy test notification for user: {current_user.id}')
            return jsonify({'message': gettext('Test notification successfully sent')})
        except Exception as e:
            return jsonify({'message': gettext('Error sending test notification {0}').format(e)}), 500

    @settings.route('/editNotificationSettings/<int:notification_settings_id>', methods=['POST'])
    @login_required
    @validate()
    def editNotificationSettings(notification_settings_id: int, form: EditNotificationsSettingsModel):
        try:
            notificationSettings = get_notification_settings_by_id(notification_settings_id)
        except ValueError:
            abort(404)

        if form.model_extra is None:
            abort(400)

        notificationTypes = {}
        for notificationType in NotificationType.get_sorted():
            for itemName, itemValue in form.model_extra.items():
                if notificationType.name == itemName:
                    notificationTypes[notificationType] = itemValue.strip().lower() == 'on'
                    break
            else:
                notificationTypes[notificationType] = False

        notificationSettings.update(notificationTypes)
        db.session.commit()

        LOGGER.debug(
            f'Updated notification settings for provider "{notificationSettings.provider_type.name}" for user: {current_user.id}'
        )

        return redirect(url_for('settings.settingsShow'))

    def __is_allowed_custom_field_name(form: CustomWorkoutFieldFormModel):
        if form.name.lower() in RESERVED_FIELD_NAMES:
            flash(
                gettext(
                    'The specified field name "{0}" conflicts with a reserved field name and therefore can\'t '
                    'be used as custom field name.'
                ).format(form.name)
            )
            return False

        existingCustomFields = (
            CustomWorkoutField.query.filter(CustomWorkoutField.user_id == current_user.id)
            .filter(CustomWorkoutField.workout_type == form.workout_type)
            .all()
        )
        existingCustomFieldNames = [item.name.lower() for item in existingCustomFields]
        if form.name.lower() in existingCustomFieldNames:
            flash(gettext('The specified field name "{0}" already exists.').format(form.name))
            return False

        return True

    def __is_allowed_participant_name(form: ParticipantFormModel):
        existingParticipants = Participant.query.filter(Participant.user_id == current_user.id).all()
        existingParticipantNames = [item.name.lower() for item in existingParticipants]
        if form.name.lower() in existingParticipantNames:
            flash(gettext('The specified participant name "{0}" already exists.').format(form.name))
            return False

        return True

    def __get_info_items() -> list[DistanceWorkoutInfoItem]:
        infoItems: list[DistanceWorkoutInfoItem] = DistanceWorkoutInfoItem.query.filter(
            DistanceWorkoutInfoItem.user_id == current_user.id
        ).all()

        infoItems.sort(key=lambda item: item.type.get_localized_name().lower())

        return infoItems

    def __get_tile_render_url() -> str:
        if not current_user.isTileHuntingAccessActivated:
            return ''

        tileRenderUrl = url_for(
            'maps.renderAllTileHuntingTilesViaShareCode',
            share_code=current_user.tileHuntingShareCode,
            zoom=0,
            x=0,
            y=0,
            _external=True,
        )
        tileRenderUrl = tileRenderUrl.split('/0/0/0')[0]
        tileRenderUrl = tileRenderUrl + '/{z}/{x}/{y}.png'
        return tileRenderUrl

    def __get_ntfy_settings() -> EditNtfySettingsModel:
        ntfySettings = current_user.get_ntfy_settings()
        if ntfySettings is None:
            return EditNtfySettingsModel(is_active=False)

        return EditNtfySettingsModel(
            is_active=True,
            ntfy_url=ntfySettings.server_url,
            ntfy_topic=ntfySettings.topic,
            ntfy_username=ntfySettings.username,
        )

    def __get_all_notification_settings() -> dict[str, NotificationSettings]:
        allNotificationSettings = {}
        for providerType in NotificationProviderType:
            allNotificationSettings[providerType.name] = get_notification_settings_by_user_by_provider_type(
                current_user.id, providerType
            )

        return allNotificationSettings

    return settings
