import sqlalchemy as sa
from alembic import op
from sqlalchemy import Inspector

revision = '7e2f6db4daa3'
down_revision = '45fe1b70d3a1'
branch_labels = None
depends_on = None


def __get_user_column_names() -> list[str]:
    inspector = Inspector.from_engine(op.get_bind().engine)
    return [column['name'] for column in inspector.get_columns('user')]


def upgrade():
    columnNames = __get_user_column_names()

    if 'isMonthGoalAdaptedToSickness' not in columnNames:
        op.add_column(
            'user',
            sa.Column('isMonthGoalAdaptedToSickness', sa.Boolean(), nullable=True, default=False),
        )

    op.execute(
        'UPDATE "user" SET "isMonthGoalAdaptedToSickness"=False WHERE "user"."isMonthGoalAdaptedToSickness" IS NULL;'
    )
    op.alter_column('user', 'isMonthGoalAdaptedToSickness', existing_type=sa.Boolean(), nullable=False)

    if 'isMonthGoalAdaptedToVacation' not in columnNames:
        op.add_column(
            'user',
            sa.Column('isMonthGoalAdaptedToVacation', sa.Boolean(), nullable=True, default=False),
        )

    op.execute(
        'UPDATE "user" SET "isMonthGoalAdaptedToVacation"=False WHERE "user"."isMonthGoalAdaptedToVacation" IS NULL;'
    )
    op.alter_column('user', 'isMonthGoalAdaptedToVacation', existing_type=sa.Boolean(), nullable=False)


def downgrade():
    columnNames = __get_user_column_names()

    if 'isMonthGoalAdaptedToSickness' in columnNames:
        op.drop_column('user', 'isMonthGoalAdaptedToSickness')

    if 'isMonthGoalAdaptedToVacation' in columnNames:
        op.drop_column('user', 'isMonthGoalAdaptedToVacation')
