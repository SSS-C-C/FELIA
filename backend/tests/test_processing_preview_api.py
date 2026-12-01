import base64

import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.main import app


def test_processing_preview_with_synthetic_image():
    image = np.zeros((40, 40, 3), dtype=np.uint8)
    image[10:30, 10:30] = (0, 220, 0)
    ok, jpg = cv2.imencode('.jpg', image)
    assert ok
    response = TestClient(app).post('/api/processing/preview', json={
        'image_base64': base64.b64encode(jpg.tobytes()).decode(),
        'color_space': 'RGB', 'channel': 1,
        'roi_method': 'WHOLE_IMAGE', 'segmentation_method': 'OTSU',
    })
    assert response.status_code == 200, response.text
    data = response.json()
    assert data['roi_pixels'] == 1600
    assert 0 < data['fr_percent'] < 100
    assert data['mask_png'].startswith('data:image/png;base64,')
    assert data['overlay_png'].startswith('data:image/png;base64,')


def test_processing_requires_explicit_settings():
    response = TestClient(app).post('/api/processing/preview', json={
        'image_base64': 'aGVsbG8=', 'color_space': 'HSV',
        'roi_method': 'WHOLE_IMAGE', 'segmentation_method': 'OTSU',
    })
    assert response.status_code == 422
