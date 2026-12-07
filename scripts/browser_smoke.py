from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright, expect
import json
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        context=browser.new_context(viewport={'width':900,'height':1100})
        page=context.new_page()
        errors=[]
        page.on('pageerror',lambda err: errors.append(str(err)))
        page.route('**/data/knowledge.json',lambda route:route.fulfill(json={'format':'atria-knowledge-update-v1','updated':'2026-12-07','entries':[{'title':'Test entry only','keywords':'smoke test','body':'Testing only, never published.','source':'https://example.com/','verified':'2026-12-07'}]}))
        page.goto(url)
        expect(page.locator('#matchCount')).to_have_text('13 tools')
        expect(page.locator('#remoteKnowledgeStatus')).to_contain_text('1 published entries')
        page.locator('#appSearch').fill('phsyics')
        expect(page.locator('#searchHint')).to_contain_text('SparkLab')
        page.locator('#clearSearch').click()
        page.evaluate("navigator.serviceWorker.ready")
        page.wait_for_function("navigator.serviceWorker.controller !== null")
        def open_tool(name):
            page.locator('#appSearch').fill(name)
            page.locator('#appSearch').press('Enter')
            return page.frame_locator('iframe.active')
        def home():
            page.locator('button.nav[data-view=launch]').click()
            page.locator('#clearSearch').click()
        for name in ['Shieldline','Learnloop','TrackLens','SparkLab']:
            frame=open_tool(name)
            expect(frame.locator('h1').first).to_be_visible()
            home()
        # Test the assistant through its actual chat interface.
        result=page.evaluate("async () => await respond('Solve 4(x-2)=3x+7')")
        assert 'x = 15' in result[0], result
        result=page.evaluate("async () => await respond('Find mean and median of 3, 7, 9, 21')")
        assert 'Mean: 10' in result[0] and 'Median: 8' in result[0], result
        result=page.evaluate("async () => await respond('Convert 54 km/h to m/s')")
        assert '= 15 m/s' in result[0], result
        frame=open_tool('Calculator')
        frame.get_by_label('Calculation').fill('(25+5)*3')
        frame.get_by_role('button',name='Calculate',exact=True).click()
        expect(frame.locator('#out')).to_have_text('90')
        home()
        frame=open_tool('Notepad')
        frame.get_by_label('Your notes').fill('Saved during test')
        frame.get_by_role('button',name='Save',exact=True).click()
        expect(frame.locator('#out')).to_have_text('Saved on this device.')
        home()
        frame=open_tool('Unit Converter')
        frame.get_by_label('Value').fill('1000')
        frame.get_by_role('button',name='Convert',exact=True).click()
        expect(frame.locator('#out')).to_have_text('1 km')
        home()
        frame=open_tool('JSON Studio')
        frame.get_by_role('button',name='Format',exact=True).click()
        expect(frame.locator('#out')).to_contain_text('"version": 6')
        home()
        frame=open_tool('Password Maker')
        frame.get_by_role('button',name='Generate password').click()
        assert len(frame.locator('#out').text_content())==24
        home()
        frame=open_tool('Date Calculator')
        frame.get_by_label('Start date').fill('2024-02-28')
        frame.get_by_label('End date').fill('2024-03-01')
        frame.get_by_role('button',name='Calculate days').click()
        expect(frame.locator('#out')).to_have_text('2 days')
        home()
        # Confirm a real cache-backed offline reload rather than only a loaded page.
        page.unroute('**/data/knowledge.json')
        context.set_offline(True)
        page.goto(url)
        expect(page.locator('#matchCount')).to_have_text('13 tools')
        frame=open_tool('Calculator')
        frame.get_by_role('button',name='Calculate',exact=True).click()
        expect(frame.locator('#out')).to_have_text('90')
        home()
        frame=open_tool('Notepad')
        expect(frame.get_by_label('Your notes')).to_have_value('Saved during test')
        assert not errors,errors
        browser.close()
    print('Browser smoke tests passed: search, original tool loading, six utilities, knowledge update, offline reload and note persistence.')
finally:
    server.shutdown()
