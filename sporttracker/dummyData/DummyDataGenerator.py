import logging
import os
import random
import uuid
from datetime import date, datetime, timedelta
from typing import ClassVar

from dateutil.relativedelta import relativedelta
from faker import Faker

from sporttracker import Constants
from sporttracker.absence.AbsenceEntity import Absence
from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.bodyWeight.BodyWeightEntity import BodyWeight
from sporttracker.db import db
from sporttracker.equipment.bike.BikeEntity import Bike
from sporttracker.equipment.clothes.ClothesEntity import Clothes
from sporttracker.equipment.clothes.ClothesType import ClothesType
from sporttracker.equipment.custom.CustomEquipmentEntity import CustomEquipment
from sporttracker.equipment.EquipmentEntity import Equipment
from sporttracker.equipment.presets.EquipmentPresetEntity import EquipmentPreset
from sporttracker.gpx.GpxMetadataEntity import GpxMetadata
from sporttracker.gpx.GpxService import GpxService
from sporttracker.longDistanceTour.LongDistanceTourEntity import (
    LongDistanceTour,
    LongDistanceTourPlannedTourAssociation,
)
from sporttracker.maintenance.MaintenanceEntity import Maintenance
from sporttracker.maintenance.MaintenanceEventInstanceEntity import MaintenanceEventInstance
from sporttracker.monthGoal.MonthGoalEntity import MonthGoalCount, MonthGoalDistance, MonthGoalDuration
from sporttracker.notification.NotificationService import NotificationService
from sporttracker.plannedTour.PlannedTourEntity import PlannedTour
from sporttracker.plannedTour.TravelDirection import TravelDirection
from sporttracker.plannedTour.TravelType import TravelType
from sporttracker.user.CustomWorkoutFieldEntity import CustomWorkoutField, CustomWorkoutFieldType
from sporttracker.user.ParticipantEntity import Participant
from sporttracker.user.UserEntity import Language, User, create_user
from sporttracker.workout.distance.DistanceWorkoutEntity import DistanceWorkout
from sporttracker.workout.fitness.FitnessWorkoutCategory import (
    FitnessWorkoutCategoryType,
    update_workout_categories_by_workout_id,
)
from sporttracker.workout.fitness.FitnessWorkoutEntity import FitnessWorkout
from sporttracker.workout.fitness.FitnessWorkoutType import FitnessWorkoutType
from sporttracker.workout.heartRate.HeartRateEntity import HeartRateEntity
from sporttracker.workout.WorkoutEntity import Workout
from sporttracker.workout.WorkoutType import WorkoutType

LOGGER = logging.getLogger(Constants.APP_NAME)


class DummyDataGenerator:
    NUMBER_OF_MONTHS = 12
    NUMBER_OF_TRACKS_PER_MONTH_BIKING = 7
    NUMBER_OF_TRACKS_PER_MONTH_RUNNING = 2
    NUMBER_OF_TRACKS_PER_MONTH_HIKING = 1
    NUMBER_OF_TRACKS_PER_MONTH_FITNESS = 2
    AVERAGE_SPEED_IN_KMH_BIKING = 22
    AVERAGE_SPEED_IN_KMH_RUNNING = 10
    AVERAGE_SPEED_IN_KMH_HIKING = 4
    WORKOUT_NAMES: ClassVar[list[str]] = ['Short trip', 'Afterwork I', 'Afterwork II', 'Berlin + Potsdam', 'Megatour']
    FITNESS_NAMES: ClassVar[list[str]] = ['Core Workout', 'HIIT', 'Leg Day', 'Biceps']
    GPX_FILE_NAMES: ClassVar[list[str]] = ['gpxTrack_1.gpx', 'gpxTrack_2.gpx']
    MAINTENANCE_EVENT_NAMES: ClassVar[list[str]] = ['chain oiled', 'new pedals', 'new front tire']

    def __init__(self, gpxService: GpxService, notificationService: NotificationService):
        self._now = datetime.now().date()
        self._previousMonth = self._now - timedelta(days=30)
        self._previousPreviousMonth = self._previousMonth - timedelta(days=30)
        self._gpxService = gpxService
        self._notificationService = notificationService

    def generate(self) -> None:
        user = self.__generate_demo_user('demo', 'demo')
        user2 = self.__generate_demo_user('john', '123')

        if Workout.query.count() == 0:
            self.__generate_demo_participants(user)

            self.__generate_demo_custom_field(user)

            equipment = self.__generate_demo_equipment(user)
            self.__generate_demo_equipment_presets(equipment, user)

            plannedTour = self.__generate_demo_planned_tours(user, user2, [1])
            self.__generate_demo_planned_tours(user2, user, [0, 1])

            vacationWithWorkouts = self.__generate_demo_absences(user)

            self.__generate_demo_workouts(
                user=user,
                workoutType=WorkoutType.BIKING,
                numberOfWorkoutsPerMonth=self.NUMBER_OF_TRACKS_PER_MONTH_BIKING,
                numberOfWorkoutsWithGpx=2,
                numberOfWorkoutsWithParticipants=2,
                numberOfWorkoutsWithSharedLink=1,
                numberOfWorkoutsWithLinkedPlannedTour=1,
                numberOfWorkoutsWithHeartRateData=1,
                plannedTour=plannedTour,
                equipment=equipment[WorkoutType.BIKING],
                averageSpeed=self.AVERAGE_SPEED_IN_KMH_BIKING,
                distanceMin=15.0,
                distanceMax=50.0,
            )

            self.__generate_demo_workouts(
                user=user,
                workoutType=WorkoutType.RUNNING,
                numberOfWorkoutsPerMonth=self.NUMBER_OF_TRACKS_PER_MONTH_RUNNING,
                numberOfWorkoutsWithGpx=2,
                numberOfWorkoutsWithParticipants=0,
                numberOfWorkoutsWithSharedLink=1,
                numberOfWorkoutsWithLinkedPlannedTour=0,
                numberOfWorkoutsWithHeartRateData=1,
                plannedTour=plannedTour,
                equipment=equipment[WorkoutType.RUNNING],
                averageSpeed=self.AVERAGE_SPEED_IN_KMH_RUNNING,
                distanceMin=2.0,
                distanceMax=6.0,
            )

            self.__generate_demo_workouts(
                user=user,
                workoutType=WorkoutType.HIKING,
                numberOfWorkoutsPerMonth=self.NUMBER_OF_TRACKS_PER_MONTH_HIKING,
                numberOfWorkoutsWithGpx=1,
                numberOfWorkoutsWithParticipants=1,
                numberOfWorkoutsWithSharedLink=1,
                numberOfWorkoutsWithLinkedPlannedTour=0,
                numberOfWorkoutsWithHeartRateData=1,
                plannedTour=plannedTour,
                equipment=equipment[WorkoutType.HIKING],
                averageSpeed=self.AVERAGE_SPEED_IN_KMH_HIKING,
                distanceMin=6.0,
                distanceMax=18.0,
            )

            self.__generate_demo_workouts_during_vacation(user, vacationWithWorkouts, equipment[WorkoutType.HIKING])

            self.__generate_demo_fitness_workouts(
                user=user,
                numberOfWorkoutsPerMonth=self.NUMBER_OF_TRACKS_PER_MONTH_FITNESS,
                numberOfWorkoutsWithParticipants=1,
                durationMin=20 * 60,
                durationMax=90 * 60,
                equipment=equipment[WorkoutType.FITNESS],
            )

            self.__generate_demo_month_goals(user)

            self.__generate_demo_maintenance_events(user)

            self.__generate_demo_long_distance_tour(user)

            self.__generate_demo_body_weight(user)

    def __generate_demo_user(self, name: str, password: str) -> User:
        user = User.query.filter_by(username=name).first()

        if user is None:
            LOGGER.debug('Creating demo user')
            user = create_user(
                username=name, password=password, isAdmin=False, language=Language.ENGLISH, currentYear=self._now.year
            )
            user.height = 180
            db.session.commit()

        return user

    def __generate_demo_equipment(self, user: User) -> dict[WorkoutType, list[Equipment]]:
        LOGGER.debug('Generate dummy equipment...')

        equipmentByWorkoutType = {
            WorkoutType.BIKING: [
                Bike(
                    name='Gravel Bike',
                    workout_type=WorkoutType.BIKING,
                    is_owned=True,
                    purchase_date=date(2021, 3, 1),
                    is_active=True,
                    user_id=user.id,
                ),
                Bike(
                    name='Old Road Bike',
                    workout_type=WorkoutType.BIKING,
                    is_owned=True,
                    purchase_date=date(2015, 5, 1),
                    is_active=False,
                    inactive_date=date(2023, 9, 1),
                    user_id=user.id,
                ),
                Clothes(
                    name='Biking Jersey',
                    workout_type=WorkoutType.BIKING,
                    is_owned=True,
                    purchase_date=date(2022, 4, 1),
                    clothes_type=ClothesType.TOPS,
                    is_active=True,
                    user_id=user.id,
                ),
                Clothes(
                    name='Biking Shoes',
                    workout_type=WorkoutType.BIKING,
                    is_owned=True,
                    purchase_date=date(2022, 4, 1),
                    clothes_type=ClothesType.SHOES,
                    is_active=True,
                    user_id=user.id,
                ),
                CustomEquipment(
                    name='Bike Trailer',
                    workout_type=WorkoutType.BIKING,
                    is_owned=True,
                    purchase_date=date(2023, 6, 1),
                    is_active=True,
                    user_id=user.id,
                ),
            ],
            WorkoutType.RUNNING: [
                Clothes(
                    name='Running Shirt',
                    workout_type=WorkoutType.RUNNING,
                    is_owned=True,
                    purchase_date=date(2022, 2, 1),
                    clothes_type=ClothesType.TOPS,
                    is_active=True,
                    user_id=user.id,
                ),
                Clothes(
                    name='Running Shoes',
                    workout_type=WorkoutType.RUNNING,
                    is_owned=True,
                    purchase_date=date(2023, 1, 1),
                    clothes_type=ClothesType.SHOES,
                    is_active=True,
                    user_id=user.id,
                ),
                CustomEquipment(
                    name='Hydration Vest',
                    workout_type=WorkoutType.RUNNING,
                    is_owned=True,
                    purchase_date=date(2023, 3, 1),
                    is_active=True,
                    user_id=user.id,
                ),
            ],
            WorkoutType.HIKING: [
                Clothes(
                    name='Hiking Jacket',
                    workout_type=WorkoutType.HIKING,
                    is_owned=True,
                    purchase_date=date(2021, 10, 1),
                    clothes_type=ClothesType.TOPS,
                    is_active=True,
                    user_id=user.id,
                ),
                Clothes(
                    name='Hiking Boots',
                    workout_type=WorkoutType.HIKING,
                    is_owned=True,
                    purchase_date=date(2021, 10, 1),
                    clothes_type=ClothesType.SHOES,
                    is_active=True,
                    user_id=user.id,
                ),
                CustomEquipment(
                    name='Trekking Poles',
                    workout_type=WorkoutType.HIKING,
                    is_owned=True,
                    purchase_date=date(2022, 5, 1),
                    is_active=True,
                    user_id=user.id,
                ),
            ],
            WorkoutType.FITNESS: [
                Clothes(
                    name='Training Shirt',
                    workout_type=WorkoutType.FITNESS,
                    is_owned=True,
                    purchase_date=date(2022, 8, 1),
                    clothes_type=ClothesType.TOPS,
                    is_active=True,
                    user_id=user.id,
                ),
                CustomEquipment(
                    name='Yoga Mat',
                    workout_type=WorkoutType.FITNESS,
                    is_owned=True,
                    purchase_date=date(2022, 8, 1),
                    is_active=True,
                    user_id=user.id,
                ),
                CustomEquipment(
                    name='Dumbbells',
                    workout_type=WorkoutType.FITNESS,
                    is_owned=True,
                    purchase_date=date(2023, 1, 1),
                    is_active=True,
                    user_id=user.id,
                ),
            ],
        }

        for equipmentItems in equipmentByWorkoutType.values():
            db.session.add_all(equipmentItems)

        db.session.commit()

        return equipmentByWorkoutType

    @staticmethod
    def __generate_demo_equipment_presets(equipment: dict[WorkoutType, list[Equipment]], user: User) -> None:
        LOGGER.debug('Generate dummy equipment presets...')

        db.session.add(
            EquipmentPreset(
                user_id=user.id,
                workout_type=WorkoutType.BIKING,
                name='Preset 1',
                equipment=random.sample(equipment[WorkoutType.BIKING], 2),
            )
        )
        db.session.commit()

    def __generate_demo_month_goals(self, user) -> None:
        db.session.add(
            MonthGoalDistance(
                type=WorkoutType.BIKING,
                year=self._now.year,
                month=self._now.month,
                distance_minimum=100 * 1000,
                distance_perfect=200 * 1000,
                user_id=user.id,
            )
        )

        db.session.add(
            MonthGoalDistance(
                type=WorkoutType.BIKING,
                year=self._previousMonth.year,
                month=self._previousMonth.month,
                distance_minimum=200 * 1000,
                distance_perfect=400 * 1000,
                user_id=user.id,
            )
        )

        db.session.add(
            MonthGoalDistance(
                type=WorkoutType.BIKING,
                year=self._previousPreviousMonth.year,
                month=self._previousPreviousMonth.month,
                distance_minimum=400 * 1000,
                distance_perfect=600 * 1000,
                user_id=user.id,
            )
        )

        db.session.add(
            MonthGoalCount(
                type=WorkoutType.RUNNING,
                year=self._now.year,
                month=self._now.month,
                count_minimum=1,
                count_perfect=4,
                user_id=user.id,
            )
        )

        db.session.add(
            MonthGoalDuration(
                type=WorkoutType.FITNESS,
                year=self._now.year,
                month=self._now.month,
                duration_minimum=2 * 60 * 60,
                duration_perfect=6 * 60 * 60,
                user_id=user.id,
            )
        )

        db.session.commit()

    def __generate_demo_workouts(
        self,
        user: User,
        workoutType: WorkoutType,
        numberOfWorkoutsPerMonth: int,
        numberOfWorkoutsWithGpx: int,
        numberOfWorkoutsWithParticipants: int,
        numberOfWorkoutsWithSharedLink: int,
        numberOfWorkoutsWithLinkedPlannedTour: int,
        numberOfWorkoutsWithHeartRateData: int,
        plannedTour: PlannedTour,
        equipment: list[Equipment],
        averageSpeed: int,
        distanceMin: float,
        distanceMax: float,
    ) -> None:
        LOGGER.debug(f'Generate dummy workouts {workoutType.name}...')

        fake = Faker()

        lastDayCurrentMonth = datetime.now().date() + relativedelta(day=31)

        for _ in range(self.NUMBER_OF_MONTHS):
            firstDay = date(year=lastDayCurrentMonth.year, month=lastDayCurrentMonth.month, day=1)

            indexesWithGpx = random.choices(range(numberOfWorkoutsPerMonth), k=numberOfWorkoutsWithGpx)
            indexesWithParticipants = random.choices(
                range(numberOfWorkoutsPerMonth), k=numberOfWorkoutsWithParticipants
            )
            indexesWithSharedLink = random.choices(range(numberOfWorkoutsPerMonth), k=numberOfWorkoutsWithSharedLink)
            indexesWithLinkedPlannedTour = random.choices(
                range(numberOfWorkoutsPerMonth), k=numberOfWorkoutsWithLinkedPlannedTour
            )
            indexesWithHeartRateData = random.choices(
                range(numberOfWorkoutsPerMonth), k=numberOfWorkoutsWithHeartRateData
            )

            for index in range(numberOfWorkoutsPerMonth):
                fakeTime = fake.date_time_between_dates(firstDay, lastDayCurrentMonth)
                distance = round(random.uniform(distanceMin, distanceMax), 2)
                duration = distance / averageSpeed * 60 * 60
                heartRate = random.randint(85, 160)
                elevationSum = random.randint(17, 650)

                workout = DistanceWorkout(
                    type=workoutType,
                    name=random.choice(self.WORKOUT_NAMES),
                    start_time=fakeTime,
                    duration=duration,
                    distance=distance * 1000,
                    average_heart_rate=heartRate,
                    elevation_sum=elevationSum,
                    user_id=user.id,
                    custom_fields={},
                    share_code=None,
                )

                if index in indexesWithGpx:
                    self.__append_gpx(workout)

                if index in indexesWithParticipants:
                    workout.participants = [self.__get_participant()]

                if index in indexesWithSharedLink:
                    workout.share_code = uuid.uuid4().hex

                if index in indexesWithLinkedPlannedTour:
                    workout.planned_tour = plannedTour

                self.__assign_demo_equipment(workout, equipment)

                db.session.add(workout)
                db.session.commit()

                if index in indexesWithGpx:
                    self._gpxService.add_visited_tiles_for_workout(workout, 14, user.id)

                if index in indexesWithHeartRateData:
                    self.__generate_dummy_heart_rate_data(workout)

            lastDayCurrentMonth = lastDayCurrentMonth - relativedelta(months=1)

    def __append_gpx(self, item: DistanceWorkout | PlannedTour) -> None:
        currentDirectory = os.path.abspath(os.path.dirname(__file__))
        dummyDataDirectory = os.path.join(os.path.dirname(currentDirectory), 'dummyData')
        sourcePath = os.path.join(dummyDataDirectory, random.choice(self.GPX_FILE_NAMES))

        filename = uuid.uuid4().hex
        with open(sourcePath, 'rb') as f:
            self._gpxService.create_zip(filename, f.read())

        gpxMetadata = GpxMetadata(
            gpx_file_name=filename,
            length=random.uniform(20 * 1000.0, 60 * 1000.0),
            elevation_minimum=random.randint(30, 200),
            elevation_maximum=random.randint(220, 400),
            uphill=random.randint(30, 400),
            downhill=random.randint(30, 400),
            editor_link=None,
        )

        db.session.add(gpxMetadata)
        db.session.commit()

        item.gpx_metadata_id = gpxMetadata.id

    def __generate_demo_fitness_workouts(
        self,
        user: User,
        numberOfWorkoutsPerMonth: int,
        numberOfWorkoutsWithParticipants: int,
        durationMin: int,
        durationMax: int,
        equipment: list[Equipment],
    ) -> None:
        LOGGER.debug('Generate dummy fitness workouts...')

        fake = Faker()

        lastDayCurrentMonth = datetime.now().date() + relativedelta(day=31)

        for _ in range(self.NUMBER_OF_MONTHS):
            firstDay = date(year=lastDayCurrentMonth.year, month=lastDayCurrentMonth.month, day=1)

            indexesWithParticipants = random.choices(
                range(numberOfWorkoutsPerMonth), k=numberOfWorkoutsWithParticipants
            )

            for index in range(numberOfWorkoutsPerMonth):
                fakeTime = fake.date_time_between_dates(firstDay, lastDayCurrentMonth)
                duration = round(random.uniform(durationMin, durationMax), 2)
                fitnessWorkoutType = random.choice([x for x in FitnessWorkoutType])
                fitnessWorkoutCategory = random.choice([x for x in FitnessWorkoutCategoryType])

                workout = FitnessWorkout(
                    name=random.choice(self.FITNESS_NAMES),
                    type=WorkoutType.FITNESS,
                    start_time=fakeTime,
                    duration=duration,
                    user_id=user.id,
                    custom_fields={},
                    fitness_workout_type=fitnessWorkoutType,  # type: ignore[call-arg]
                )

                if index in indexesWithParticipants:
                    workout.participants = [self.__get_participant()]

                self.__assign_demo_equipment(workout, equipment)

                db.session.add(workout)
                db.session.commit()

                update_workout_categories_by_workout_id(workout.id, [fitnessWorkoutCategory])

            lastDayCurrentMonth = lastDayCurrentMonth - relativedelta(months=1)

    def __generate_demo_maintenance_events(self, user) -> None:
        lastDayCurrentMonth = datetime.now().date()

        fake = Faker()

        maintenances = []
        for name in self.MAINTENANCE_EVENT_NAMES:
            maintenance = Maintenance(
                type=WorkoutType.BIKING,
                description=name,
                user_id=user.id,
                is_reminder_active=True,
                reminder_limit=200 * 1000,
            )

            db.session.add(maintenance)
            maintenances.append(maintenance)

        db.session.commit()

        for _ in range(self.NUMBER_OF_MONTHS):
            firstDay = date(year=lastDayCurrentMonth.year, month=lastDayCurrentMonth.month, day=1)
            fakeTime = fake.date_time_between_dates(firstDay, lastDayCurrentMonth)

            db.session.add(
                MaintenanceEventInstance(
                    event_date=fakeTime,
                    maintenance_id=random.choice(maintenances).id,
                )
            )

            lastDayCurrentMonth = lastDayCurrentMonth - relativedelta(months=1)

        db.session.commit()

        self._notificationService.on_distance_workout_updated(user.id, Workout(type=WorkoutType.BIKING), None, None)

    def __generate_demo_participants(self, user) -> None:
        db.session.add(Participant(name='John Doe', user_id=user.id))
        db.session.add(Participant(name='Jane', user_id=user.id))
        db.session.commit()

    def __get_participant(self) -> Participant:
        return Participant.query.first()

    @staticmethod
    def __assign_demo_equipment(workout: Workout, equipment: list[Equipment]) -> None:
        activeEquipment = [item for item in equipment if item.is_active]
        if not activeEquipment:
            return

        workout.equipment = random.sample(activeEquipment, k=random.randint(1, min(2, len(activeEquipment))))

    def __generate_demo_custom_field(self, user) -> None:
        db.session.add(
            CustomWorkoutField(
                type=CustomWorkoutFieldType.STRING,
                workout_type=WorkoutType.BIKING,
                name='Bike',
                is_required=False,
                user_id=user.id,
            )
        )
        db.session.commit()

    def __generate_demo_planned_tours(self, user: User, sharedUser: User, sharedIndexes: list[int]) -> PlannedTour:
        fake = Faker()

        lastPlannedTour = None

        for index in range(2):
            fakeTime = fake.date_time_between_dates(datetime.now() - timedelta(days=90), datetime.now())

            shared_users = []
            if index in sharedIndexes:
                shared_users = [sharedUser]

            share_code = None
            if index in sharedIndexes:
                share_code = uuid.uuid4().hex

            plannedTour = PlannedTour(
                type=WorkoutType.BIKING,
                creation_date=fakeTime,
                last_edit_date=fakeTime,
                last_edit_user_id=user.id,
                name=random.choice(self.WORKOUT_NAMES),
                user_id=user.id,
                shared_users=shared_users,
                arrival_method=TravelType.TRAIN,
                departure_method=TravelType.NONE,
                direction=TravelDirection.SINGLE,
                share_code=share_code,
            )

            self.__append_gpx(plannedTour)
            db.session.add(plannedTour)

            self._gpxService.add_planned_tiles_for_planned_tour(plannedTour, 14)

            if index in sharedIndexes:
                self._notificationService.on_planned_tour_created(plannedTour)

            lastPlannedTour = plannedTour

        db.session.commit()

        return lastPlannedTour  # type: ignore[return-value]

    def __generate_demo_long_distance_tour(self, user) -> None:
        fake = Faker()

        fakeTime = fake.date_time_between_dates(datetime.now() - timedelta(days=90), datetime.now())

        longDistanceTour = LongDistanceTour(
            type=WorkoutType.BIKING,
            creation_date=fakeTime,
            last_edit_date=fakeTime,
            last_edit_user_id=user.id,
            name='Tour Germany',
            user_id=user.id,
            shared_users=[],
        )
        db.session.add(longDistanceTour)
        db.session.commit()

        plannedTourIds = []
        for index in range(1, 6):
            fakeTime = fake.date_time_between_dates(datetime.now() - timedelta(days=90), datetime.now())

            plannedTour = PlannedTour(
                type=WorkoutType.BIKING,
                creation_date=fakeTime,
                last_edit_date=fakeTime,
                last_edit_user_id=user.id,
                name=f'Tour Germany - Stage {index}',
                user_id=user.id,
                shared_users=[],
                arrival_method=TravelType.TRAIN,
                departure_method=TravelType.NONE,
                direction=TravelDirection.SINGLE,
                share_code=None,
            )

            self.__append_gpx(plannedTour)
            db.session.add(plannedTour)
            db.session.commit()

            plannedTourIds.append(plannedTour.id)

        for order, linkedPlannedTourId in enumerate(plannedTourIds):
            association = LongDistanceTourPlannedTourAssociation(
                long_distance_tour_id=longDistanceTour.id, planned_tour_id=linkedPlannedTourId, order=order
            )
            db.session.add(association)
            db.session.commit()

    def __generate_demo_absences(self, user: User) -> Absence:
        LOGGER.debug('Generate dummy absences...')

        firstDayCurrentMonth = self._now.replace(day=1)

        firstDayThreeMonthsAgo = firstDayCurrentMonth - relativedelta(months=3)
        longVacationStart = firstDayThreeMonthsAgo - timedelta(days=random.randint(4, 7))
        longVacation = Absence(
            type=AbsenceType.VACATION,
            start_date=longVacationStart,
            end_date=longVacationStart + timedelta(days=13),
            note='Summer vacation',
            user_id=user.id,
        )

        sicknessStart = firstDayCurrentMonth - relativedelta(months=5) + timedelta(days=random.randint(5, 15))
        sickness = Absence(
            type=AbsenceType.SICKNESS,
            start_date=sicknessStart,
            end_date=sicknessStart + timedelta(days=random.randint(3, 5)),
            note='Flu',
            user_id=user.id,
        )

        shortVacationStart = firstDayCurrentMonth + relativedelta(day=19)
        shortVacation = Absence(
            type=AbsenceType.VACATION,
            start_date=shortVacationStart,
            end_date=shortVacationStart + timedelta(days=6),
            note=None,
            user_id=user.id,
        )

        db.session.add_all([longVacation, sickness, shortVacation])

        user.isMonthGoalAdaptedToVacation = True

        db.session.commit()
        return shortVacation

    def __generate_demo_workouts_during_vacation(
        self, user: User, vacation: Absence, equipment: list[Equipment]
    ) -> None:
        LOGGER.debug('Generate dummy workouts during vacation...')

        fake = Faker()

        for _ in range(2):
            distance = round(random.uniform(8.0, 16.0), 2)

            workout = DistanceWorkout(
                type=WorkoutType.HIKING,
                name=random.choice(self.WORKOUT_NAMES),
                start_time=fake.date_time_between_dates(vacation.start_date, vacation.end_date),
                duration=distance / self.AVERAGE_SPEED_IN_KMH_HIKING * 60 * 60,
                distance=distance * 1000,
                average_heart_rate=random.randint(85, 160),
                elevation_sum=random.randint(17, 650),
                user_id=user.id,
                custom_fields={},
                share_code=None,
            )
            self.__assign_demo_equipment(workout, equipment)

            db.session.add(workout)
            db.session.commit()

    def __generate_demo_body_weight(self, user) -> None:
        LOGGER.debug('Generate dummy body weight entries...')

        fake = Faker()

        lastDayCurrentMonth = datetime.now().date() + relativedelta(day=31)
        currentWeight = 86 * 1000

        for _ in range(self.NUMBER_OF_MONTHS):
            firstDay = date(year=lastDayCurrentMonth.year, month=lastDayCurrentMonth.month, day=1)

            for _ in range(10):
                fakeTime = fake.date_time_between_dates(firstDay, lastDayCurrentMonth)
                currentWeight = currentWeight + random.randint(-6, 3) * 100

                db.session.add(BodyWeight(datetime=fakeTime, weight=currentWeight, user_id=user.id))

            lastDayCurrentMonth = lastDayCurrentMonth - relativedelta(months=1)

        db.session.commit()

    @staticmethod
    def __generate_dummy_heart_rate_data(workout: Workout) -> None:
        lastTime = datetime(
            year=workout.start_time.year,
            month=workout.start_time.month,
            day=workout.start_time.day,
            hour=workout.start_time.hour,
            minute=workout.start_time.minute,
            second=workout.start_time.second,
            microsecond=0,
        )

        for _ in range(1000):
            lastTime = lastTime + timedelta(seconds=random.randint(1, 5))
            db.session.add(HeartRateEntity(workout_id=workout.id, timestamp=lastTime, bpm=random.randint(85, 185)))
