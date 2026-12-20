from decimal import Decimal, InvalidOperation

from core.repositories import ProjectRepository, WorkerRepository
from core.repositories.assignment_repository import AssignmentRepository


class WorkerService:
    def __init__(self):
        self.workers = WorkerRepository()
        self.projects = ProjectRepository()
        self.assignments = AssignmentRepository()

    def list_workers(self, project_id=None):
        if project_id:
            return self.workers.list_by_project(project_id)
        return self.workers.list_all()

    def get_worker(self, worker_id):
        return self.workers.get_by_id(worker_id)

    def create_worker(self, project_id, name, skills_text="", capacity_hours="40"):
        clean = self._clean_fields(project_id, name, skills_text, capacity_hours)
        if clean["errors"]:
            return None, clean["errors"]
        worker = self.workers.create(
            clean["project"],
            clean["name"],
            clean["skills"],
            clean["capacity_hours"],
        )
        return worker, {}

    def update_worker(self, worker, project_id, name, skills_text="", capacity_hours="40"):
        clean = self._clean_fields(project_id, name, skills_text, capacity_hours)
        if clean["errors"]:
            return None, clean["errors"]
        old_project_id = worker.project_id
        updated = self.workers.update(
            worker,
            clean["project"],
            clean["name"],
            clean["skills"],
            clean["capacity_hours"],
        )
        if old_project_id != updated.project_id:
            self.assignments.delete_for_worker_in_project(
                updated.id,
                old_project_id,
            )
        return updated, {}

    def transfer_workers(self, source_project_id, target_project_id, worker_ids):
        errors = {}
        source = None
        target = None

        if not source_project_id:
            errors["source_project_id"] = "Choose the project to take workers from."
        else:
            source = self.projects.get_by_id(source_project_id)
            if source is None:
                errors["source_project_id"] = "Source project was not found."

        if not target_project_id:
            errors["target_project_id"] = "Choose the project to move workers to."
        else:
            target = self.projects.get_by_id(target_project_id)
            if target is None:
                errors["target_project_id"] = "Target project was not found."

        if source is not None and target is not None and source.id == target.id:
            errors["target_project_id"] = "Target project must be different from the source."

        selected_ids = self.parse_worker_ids(worker_ids)
        if len(selected_ids) == 0:
            errors["worker_ids"] = "Select at least one worker."

        if errors:
            return 0, errors

        workers = self.workers.list_by_ids(selected_ids)
        moved = 0
        for worker in workers:
            if worker.project_id != source.id:
                continue
            old_project_id = worker.project_id
            self.workers.move_to_project(worker, target)
            self.assignments.delete_for_worker_in_project(worker.id, old_project_id)
            moved = moved + 1

        if moved == 0:
            errors["worker_ids"] = "Selected workers were not found in the source project."
            return 0, errors

        return moved, {}

    def parse_worker_ids(self, worker_ids):
        selected_ids = []
        if not worker_ids:
            return selected_ids
        for raw_id in worker_ids:
            try:
                worker_id = int(raw_id)
            except (TypeError, ValueError):
                continue
            if worker_id not in selected_ids:
                selected_ids.append(worker_id)
        return selected_ids

    def delete_worker(self, worker):
        self.workers.delete(worker)

    def skills_to_text(self, skills):
        if not skills:
            return ""
        return ", ".join(skills)

    def _clean_fields(self, project_id, name, skills_text, capacity_hours):
        errors = {}
        clean_name = (name or "").strip()
        project = None

        if not project_id:
            errors["project_id"] = "Project is required."
        else:
            project = self.projects.get_by_id(project_id)
            if project is None:
                errors["project_id"] = "Selected project was not found."

        if not clean_name:
            errors["name"] = "Name is required."
        elif len(clean_name) > 200:
            errors["name"] = "Name must be at most 200 characters."

        skills = self._parse_skills(skills_text)

        try:
            hours = Decimal(str(capacity_hours).strip())
            if hours <= 0:
                errors["capacity_hours"] = "Capacity must be greater than 0."
        except (InvalidOperation, AttributeError):
            hours = None
            errors["capacity_hours"] = "Capacity must be a number."

        return {
            "project": project,
            "name": clean_name,
            "skills": skills,
            "capacity_hours": hours,
            "errors": errors,
        }

    def _parse_skills(self, skills_text):
        text = (skills_text or "").strip()
        if text == "":
            return []
        skills = []
        for part in text.split(","):
            skill = part.strip()
            if skill != "" and skill not in skills:
                skills.append(skill)
        return skills
