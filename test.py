"""Offline PixelCrate integration tests by vbqu."""
import io
import os
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


def fixtures(folder):
    files = []
    for i, name in enumerate(['Highlands', 'Dunes', 'Blue hour']):
        path = folder / (name + '.png')
        base, sun, ridge, valley = [
            ('#ffbe95', '#ffe8ad', '#ac5f73', '#593855'),
            ('#ffe6b3', '#ff694d', '#ed8642', '#b34826'),
            ('#829de1', '#fff0d4', '#364d9b', '#152467'),
        ][i]
        image = Image.new('RGB', (1600, 1000), base)
        draw = ImageDraw.Draw(image)
        x = [920, 420, 800][i]
        draw.ellipse((x-180,120,x+180,480), fill=sun)
        draw.polygon([(0,630),(510,330),(870,620),(1390,380),(1600,440),
                      (1600,1000),(0,1000)], fill=ridge)
        draw.polygon([(0,500),(810,780),(1600,460),(1600,1000),(0,1000)], fill=valley)
        image = Image.blend(image, Image.effect_noise(image.size, 40).convert('RGB'), .11)
        image.save(path)
        files.append(path)
    return files


def download(page):
    with page.expect_download() as event:
        page.click('#zip')
    with zipfile.ZipFile(event.value.path()) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(z.namelist()))
        return [z.read(n) for n in z.namelist()]


def run(folder):
    files = fixtures(folder)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page = browser.new_page(viewport={'width': 1320, 'height': 980})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(Path(__file__).with_name('index.html').resolve().as_uri())
        page.context.set_offline(True)
        page.fill('#target', '35')
        page.set_input_files('#picker', files)
        page.click('#run')
        page.wait_for_selector('#zip:enabled')
        assert 'NaN' not in page.inner_text('#items')
        page.screenshot(path='preview.png', full_page=True)
        results = download(page)
        assert len(results) == 3
        for data in results:
            image = Image.open(io.BytesIO(data))
            image.load()
            assert image.format == 'WEBP' and len(data) <= 35000
        page.click('#clear')
        alpha = folder / 'alpha.png'
        Image.new('RGBA', (120, 80), (255,0,0,0)).save(alpha)
        bad = folder / 'bad.jpg'
        bad.write_bytes(b'broken')
        page.set_input_files('#picker', [alpha,alpha,bad,files[0]])
        page.select_option('#format','image/jpeg')
        page.select_option('#edge','512')
        page.fill('#target','4')
        page.click('#run')
        page.wait_for_selector('#zip:enabled')
        assert '1 failed' in page.inner_text('#status')
        results = download(page)
        assert len(results) == 3
        for data in results:
            img = Image.open(io.BytesIO(data))
            assert img.format == 'JPEG' and max(img.size) <= 512 and len(data) <= 4000
        assert Image.open(io.BytesIO(results[0])).getpixel((0,0)) == (255,255,255)
        page.select_option('#format','image/webp')
        assert page.is_disabled('#zip')
        page.click('#run')
        page.wait_for_selector('#zip:enabled')
        assert Image.open(io.BytesIO(download(page)[0])).getpixel((0,0))[3] == 0
        page.set_viewport_size({'width':375, 'height':812})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp))
    print('PixelCrate tests passed.')
