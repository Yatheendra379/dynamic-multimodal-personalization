import asyncio
import time
import httpx
import pytest
import pytest_asyncio
from app import main

@pytest_asyncio.fixture(autouse=True)
async def lifecycle():
    async with main.lifespan(main.app):
        yield

@pytest.mark.asyncio
async def test_success_cache_and_sources(monkeypatch):
    main.cache.clear()
    async def text(prompt):
        assert 'Trusted context' in prompt
        return 'Explore your next bag.'
    async def image(prompt): return {'mime_type':'image/png','base64':'aGVsbG8=','kind':'generated'}
    monkeypatch.setattr(main,'model_text',text)
    monkeypatch.setattr(main,'model_image',image)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app),base_url='http://test') as c:
        body={'product':'Everyday bag'}
        first=(await c.post('/v1/generate',json=body)).json()
        second=(await c.post('/v1/generate',json=body)).json()
    assert first['status']=={'text':'generated','image':'generated'}
    assert first['sources'] and second['cached']
    assert first['request_id']!=second['request_id']

@pytest.mark.asyncio
async def test_deadline_and_concurrency(monkeypatch):
    main.cache.clear()
    monkeypatch.setattr(main,'BUDGET',.08)
    async def slow(prompt): await asyncio.sleep(5)
    monkeypatch.setattr(main,'model_text',slow)
    monkeypatch.setattr(main,'model_image',slow)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app),base_url='http://test') as c:
        start=time.monotonic()
        results=await asyncio.gather(*(c.post('/v1/generate',json={'product':f'Bag {i}'}) for i in range(24)))
    assert time.monotonic()-start<1
    for response in results:
        body=response.json()
        assert body['status']=={'text':'fallback','image':'fallback'}
        assert body['errors']['text']=='deadline_exceeded'
        assert body['content']['image']['kind']=='brand_template'

@pytest.mark.asyncio
async def test_failure_validation_auth(monkeypatch):
    async def fail(prompt): raise RuntimeError('unavailable')
    monkeypatch.setattr(main,'model_text',fail)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app),base_url='http://test') as c:
        r=await c.post('/v1/generate',json={'product':'Test failure','modalities':['text']})
        assert r.json()['status']['text']=='fallback'
        assert (await c.post('/v1/generate',json={'product':''})).status_code==422
        assert (await c.post('/v1/generate',json={'product':'bag','brand_id':'missing'})).status_code==404
        monkeypatch.setenv('API_KEY','test-secret')
        assert (await c.post('/v1/generate',json={'product':'bag'})).status_code==401
        assert (await c.get('/metrics')).status_code==200

def test_retrieval():
    brand=main.Brand(name='test',voice='warm',cta='Explore',documents=[main.Document(id='bags',text='bags travel carry'),main.Document(id='shoes',text='shoes running fitness'),main.Document(id='home',text='home furniture chair')])
    assert main.retrieve(brand,'running shoes')[0].id=='shoes'
