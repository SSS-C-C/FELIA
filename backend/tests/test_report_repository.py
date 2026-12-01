from app.domain.entities import Report


def _report(evaluation_id: str, version: str = "1", file_name: str = "report-v1.pdf") -> Report:
    return Report(
        evaluation_id=evaluation_id,
        file_path=f"data/reports/{file_name}",
        report_version=version,
    )


def test_create_and_retrieve_report(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-REP-0001")
    report = repositories.report.create(_report(evaluation.id))
    loaded = repositories.report.get_by_id(report.id)
    assert loaded is not None
    assert loaded.evaluation_id == evaluation.id
    assert loaded.file_path == "data/reports/report-v1.pdf"


def test_report_links_to_evaluation(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-REP-0002")
    report = repositories.report.create(_report(evaluation.id, file_name="report-v2.pdf"))
    listed = repositories.report.list_by_evaluation(evaluation.id)
    assert [r.id for r in listed] == [report.id]


def test_report_stores_path_metadata_not_generated_file(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-REP-0003")
    report = repositories.report.create(
        Report(
            evaluation_id=evaluation.id,
            file_path="data/reports/report-v3.pdf",
            report_version="3",
            notes="solo metadata de ruta; no se genera PDF con ReportLab en este hito",
        )
    )
    loaded = repositories.report.get_by_id(report.id)
    assert loaded is not None
    assert loaded.file_path == "data/reports/report-v3.pdf"
    assert loaded.notes == "solo metadata de ruta; no se genera PDF con ReportLab en este hito"
