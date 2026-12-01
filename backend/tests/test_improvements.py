"""Casos de regresión para el flujo guiado del sistema óptico."""
import base64
import cv2
import numpy as np

def encoded(image):
    ok, data = cv2.imencode('.png', image)
    assert ok
    return base64.b64encode(data.tobytes()).decode()

def test_automatic_green_orange(client):
    before = np.zeros((64,64,3),dtype=np.uint8)
    after = before.copy()
    before[10:30,10:30] = (0,240,0)
    after[10:20,10:20] = (0,240,0)
    for color in ('green','orange'):
        image_a,image_b=before.copy(),after.copy()
        if color == 'orange':
            image_a[:]=(0,0,0)
            image_b[:]=(0,0,0)
            image_a[10:30,10:30]=(0,140,240)
            image_b[10:20,10:20]=(0,140,240)
        result=client.post('/api/processing/compare',json={
            'before_base64':encoded(image_a),'after_base64':encoded(image_b),
            'roi_method':'WHOLE_IMAGE','marker_color':color})
        assert result.status_code==200, result.text
        body=result.json()
        assert body['configuration_used']['marker_color']==color
        assert body['configuration_used']['channel']==(1 if color=='green' else 0)
        assert body['threshold_used']>=0
        assert body['reduction_percent'] is not None
        assert abs(body['reduction_percent']-75)<0.01

def test_draft_roundtrip(client):
    created=client.post('/api/drafts',json={'step':1,'form':{'surface':'Baranda'},'before_base64':None,'after_base64':None})
    assert created.status_code==200,created.text
    identifier=created.json()['id']
    try:
        obtained=client.get(f'/api/drafts/{identifier}')
        assert obtained.status_code==200
        assert obtained.json()['form']['surface']=='Baranda'
        updated=client.post('/api/drafts',json={'id':identifier,'step':2,'form':{'surface':'Mesa'},'before_base64':None,'after_base64':None})
        assert updated.status_code==200
        assert client.get(f'/api/drafts/{identifier}').json()['step']==2
    finally:
        assert client.delete(f'/api/drafts/{identifier}').status_code==204
    assert client.get(f'/api/drafts/{identifier}').status_code==404


def test_pair_resolution_normalized_without_crop(client):
    before = np.zeros((80, 120, 3), dtype=np.uint8)
    after = np.zeros((40, 60, 3), dtype=np.uint8)
    before[15:65, 25:95] = (0, 240, 0)
    after[10:20, 20:40] = (0, 240, 0)
    response = client.post('/api/processing/compare', json={
        'before_base64': encoded(before), 'after_base64': encoded(after),
        'roi_method': 'WHOLE_IMAGE', 'marker_color': 'green'})
    assert response.status_code == 200, response.text
    prep = response.json()['image_preparation']
    assert prep['after_resized'] is True
    assert prep['original_sizes']['after'] == {'width': 60, 'height': 40}
    assert prep['analysis_size'] == {'width': 120, 'height': 80}

def test_pair_different_aspect_ratio_contained_without_crop(client):
    before = np.zeros((80, 120, 3), dtype=np.uint8)
    after = np.zeros((80, 80, 3), dtype=np.uint8)
    response = client.post('/api/processing/compare', json={
        'before_base64': encoded(before), 'after_base64': encoded(after),
        'roi_method': 'WHOLE_IMAGE', 'marker_color': 'green'})
    assert response.status_code == 200, response.text
    result = response.json()
    prep = result['image_preparation']
    assert prep['method'] == 'contain_with_padding_common_roi'
    assert prep['aspect_ratio_changed'] is True
    assert prep['analysis_size'] == {'width': 120, 'height': 80}
    assert result['roi_pixels'] == 80 * 80
    assert prep['common_roi_percent'] < 100
    assert 'NO está validado' in result['warning']


def test_drafts_listing_and_resume_with_image(client):
    image = np.zeros((12, 16, 3), dtype=np.uint8)
    image[2:7, 3:9] = (0, 255, 0)
    original = encoded(image)
    response = client.post('/api/drafts', json={'step':1, 'form':{'surface':'Mesa de prueba','marker_color':'green'}, 'before_base64':original, 'after_base64':None})
    assert response.status_code == 200, response.text
    identifier = response.json()['id']
    try:
        listed = client.get('/api/drafts')
        assert listed.status_code == 200
        assert any(item['id'] == identifier and item['form']['surface'] == 'Mesa de prueba' for item in listed.json())
        restored = client.get(f'/api/drafts/{identifier}')
        assert restored.status_code == 200
        assert restored.json()['before_base64'] == original
        assert restored.json()['step'] == 1
    finally:
        client.delete(f'/api/drafts/{identifier}')
