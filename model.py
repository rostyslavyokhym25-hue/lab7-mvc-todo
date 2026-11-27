from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4


class StatusZavdannia(Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


@dataclass
class Zavdannia:
    description: str
    schedule_for: datetime
    status: StatusZavdannia = StatusZavdannia.TODO
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.now)


class SkhovyshcheZavdan:
    def __init__(self):
        self._zavdannia: dict[UUID, Zavdannia] = {}

    def stvoryty_zavdannia(self, description: str, schedule_for: datetime) -> Zavdannia:
        novyi_task = Zavdannia(description=description, schedule_for=schedule_for)
        self._zavdannia[novyi_task.id] = novyi_task
        return novyi_task

    def zminyty_status(self, task_id: UUID, novyi_status: StatusZavdannia) -> Zavdannia:
        task = self.otrymaty_za_id(task_id)
        task.status = novyi_status
        return task

    def vydalyty_zavdannia(self, task_id: UUID) -> bool:
        if task_id not in self._zavdannia:
            raise KeyError(f"Zavdannia z id {task_id} ne znaideno")
        del self._zavdannia[task_id]
        return True

    def redahuvaty_zavdannia(
        self,
        task_id: UUID,
        new_description: str | None = None,
        new_schedule_for: datetime | None = None,
    ) -> Zavdannia:
        task = self.otrymaty_za_id(task_id)
        if new_description is not None and new_description.strip():
            task.description = new_description.strip()
        if new_schedule_for is not None:
            task.schedule_for = new_schedule_for
        return task

    def otrymaty_vsi(self) -> list[Zavdannia]:
        return list(self._zavdannia.values())

    def vidfiltruvaty_za_statusom(self, status: StatusZavdannia) -> list[Zavdannia]:
        return [t for t in self._zavdannia.values() if t.status == status]

    def otrymaty_za_id(self, task_id: UUID) -> Zavdannia:
        if task_id not in self._zavdannia:
            raise KeyError(f"Zavdannia z id {task_id} ne znaideno")
        return self._zavdannia[task_id]