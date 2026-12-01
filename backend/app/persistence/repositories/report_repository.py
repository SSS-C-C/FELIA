import sqlite3

from app.domain.entities import Report
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp, utc_now


def _report_from_row(row: sqlite3.Row) -> Report:
    return Report(
        id=row["id"],
        evaluation_id=row["evaluation_id"],
        file_path=row["file_path"],
        generated_at=parse_timestamp(row["generated_at"]),
        report_version=row["report_version"],
        notes=row["notes"],
    )


class ReportRepository(BaseRepository):
    TABLE = "report"

    def create(self, report: Report) -> Report:
        values = {
            "id": report.id,
            "evaluation_id": report.evaluation_id,
            "file_path": report.file_path,
            "generated_at": format_timestamp(report.generated_at or utc_now()),
            "report_version": report.report_version,
            "notes": report.notes,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(report.id)

    def get_by_id(self, report_id: str) -> Report | None:
        row = self._fetch_one("SELECT * FROM report WHERE id = ?", (report_id,))
        return _report_from_row(row) if row else None

    def list_by_evaluation(self, evaluation_id: str) -> list[Report]:
        rows = self._fetch_all(
            "SELECT * FROM report WHERE evaluation_id = ? ORDER BY generated_at ASC",
            (evaluation_id,),
        )
        return [_report_from_row(row) for row in rows]