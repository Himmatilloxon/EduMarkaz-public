# update_center_max_score.py
import numpy as np
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from edumarkaz_backend.app.models.education_center import EducationCenter
from shared.app.models.auth.users import User, UserStatus
from edumarkaz_backend.app.cruds.education_center import get_center_with_score
from uuid import UUID

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "score_config.py"


async def update_center_max_score(
    db: AsyncSession,
    config_path: Path = DEFAULT_CONFIG_PATH
) -> float:
    # Query active centers
    stmt = (
        select(EducationCenter)
        .join(User, EducationCenter.id == User.id)
        .where(User.user_status == UserStatus.active)
    )
    result = await db.execute(stmt)
    centers = result.scalars().all()

    scores = []
    for center in centers:
        result = await get_center_with_score(UUID(str(center.id)), db)  # must be async
        if result:
            print(f"→ Center {center.id} score: {result['score']}")
            scores.append(result["score"])

    # Handle empty scores list
    new_max_score = round(float(np.percentile(scores, 95)), 2) if scores else 1.0

    config_file = Path(config_path)
    config_file.parent.mkdir(parents=True, exist_ok=True)
    print(f"📄 Writing to: {config_file.resolve()}")

    config_file.write_text(f"center_max_score = {new_max_score}\n")

    return new_max_score
