import sqlalchemy as sa
from alembic import op
from sqlalchemy import Inspector

revision = '45fe1b70d3a1'
down_revision = '0b54f05536bd'
branch_labels = None
depends_on = None


def __get_table_names() -> list[str]:
    inspector = Inspector.from_engine(op.get_bind().engine)
    return inspector.get_table_names()


def upgrade():
    if 'absence' not in __get_table_names():
        op.create_table(
            'absence',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column(
                'type',
                sa.Enum('SICKNESS', 'VACATION', name='absencetype'),
                nullable=False,
            ),
            sa.Column('start_date', sa.Date(), nullable=False),
            sa.Column('end_date', sa.Date(), nullable=False),
            sa.Column('note', sa.String(), nullable=True),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id'),
        )


def downgrade():
    if 'absence' in __get_table_names():
        op.drop_table('absence')

    sa.Enum(name='absencetype').drop(op.get_bind(), checkfirst=True)
