"""Real Chromium workflow against a fresh synthetic demo, with optional evidence capture."""
import os,subprocess,sys,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]
PORT=int(os.getenv('TEST_HTTP_PORT','8050'))
URL=f'http://127.0.0.1:{PORT}'

def main():
    process=subprocess.Popen([sys.executable,'-m','rescue_dashboard','--demo','--port',str(PORT)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                with urllib.request.urlopen(URL,timeout=1) as response:
                    if response.status==200:break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('Disposable dashboard did not start.')
        with sync_playwright() as p:
            browser=p.chromium.launch()
            page=browser.new_page(viewport={'width':1440,'height':1050})
            errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
            page.goto(URL);expect(page.locator('#record-count')).to_have_text('16 animals in the current table filter')
            expect(page.get_by_text('SYNTHETIC DEMO',exact=True)).to_be_visible()
            page.get_by_text('Water rescue',exact=True).click();expect(page.locator('#record-count')).to_have_text('3 animals in the current table filter')
            page.locator('#animals input[type=radio]').nth(1).check()
            expect(page.locator('#selection')).to_contain_text('Cedar')
            page.get_by_text('Mountain / wilderness',exact=True).click();expect(page.locator('#record-count')).to_have_text('4 animals in the current table filter')
            page.get_by_text('Disaster / tracking',exact=True).click();expect(page.locator('#record-count')).to_have_text('5 animals in the current table filter')
            page.get_by_text('All animals',exact=True).click();expect(page.locator('#record-count')).to_have_text('16 animals in the current table filter')
            page.wait_for_function("() => { const p = document.querySelector('#breeds .js-plotly-plot'); return p && p.data && p.data[0].x.reduce((a,b) => a+b,0) === 16; }")
            page.locator('#coordinates .main-svg').first.wait_for()
            directory=ROOT/'docs/screenshots';directory.mkdir(parents=True,exist_ok=True)
            if os.getenv('CAPTURE_DOCS')=='1':page.screenshot(path=str(directory/'dashboard-desktop.png'),full_page=True)
            filters=page.locator('#animals .dash-filter input:not([type=button])')
            filters.nth(1).fill('NoSuchAnimal');filters.nth(1).press('Enter')
            expect(page.locator('#record-count')).to_have_text('0 animals in the current table filter')
            expect(page.locator('#selection')).to_have_text('No animal selected.')
            filters.nth(1).fill('');filters.nth(1).press('Enter')
            expect(page.locator('#record-count')).to_have_text('16 animals in the current table filter')
            page.set_viewport_size({'width':390,'height':844});page.reload()
            expect(page.locator('#record-count')).to_have_text('16 animals in the current table filter')
            page.locator('#coordinates .main-svg').first.wait_for()
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), 'Mobile page overflows horizontally'
            if os.getenv('CAPTURE_DOCS')=='1':page.screenshot(path=str(directory/'dashboard-mobile.png'),full_page=True)
            assert not errors,errors
            browser.close()
            print('Browser workflow passed: profile switching, stable row selection, empty filter, reset and mobile layout.')
    finally:
        process.terminate()
        try:process.wait(timeout=10)
        except subprocess.TimeoutExpired:process.kill();process.wait()
if __name__=='__main__':main()
