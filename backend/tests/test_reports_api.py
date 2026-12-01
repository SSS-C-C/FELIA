def test_demo_report_pdf(client):
    response = client.get('/api/reports/demo/EV-2026-0008/pdf')
    assert response.status_code == 200
    assert response.headers['content-type'] == 'application/pdf'
    assert response.content.startswith(b'%PDF')
    assert 'SMFR_EV-2026-0008_DEMO.pdf' in response.headers['content-disposition']


def test_demo_report_unknown_evaluation(client):
    response = client.get('/api/reports/demo/NO-EXISTE/pdf')
    assert response.status_code == 404
