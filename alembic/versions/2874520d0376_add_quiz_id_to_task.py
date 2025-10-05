"""add quiz_id to task"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '2874520d0376'
down_revision: Union[str, None] = '1d01c96a79fa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "tasks",
        sa.Column("quiz_id", sa.UUID(), nullable=True),
        schema="edumanage"
    )
    op.create_foreign_key(
        "fk_tasks_quiz_id",
        "tasks", "quizzes",
        ["quiz_id"], ["id"],
        source_schema="edumanage",
        referent_schema="eduquiz",
        ondelete="SET NULL"
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_tasks_quiz_id", "tasks",
        schema="edumanage", type_="foreignkey"
    )
    op.drop_column("tasks", "quiz_id", schema="edumanage")
