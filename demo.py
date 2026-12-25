"""Exercise the static dashboard and capture a synthetic six-scene walkthrough."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import subprocess
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright, expect

site=Path("site")
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start()

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROME"))
    page=browser.new_page(viewport={"width":1360,"height":960})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(f"http://127.0.0.1:{server.server_port}/")
    captions=[]

    def capture(caption):
        page.screenshot(path=Path(tmp)/f"scene{len(captions)}.png")
        captions.append(caption)

    rows=page.locator('.entry')
    heading=page.locator('#heading')
    view=page.locator('#view')
    menu=page.get_by_label("Compare evidence")
    expect(rows).to_have_count(16)
    expect(view).to_contain_text("approved by u2")
    page.screenshot(path=site/"overview.png")
    capture("The same person requested and approved a $250 refund. Suspend refund authority.")
    page.get_by_text('Controls',exact=True).click()
    expect(view).to_contain_text("RAS-AI")
    capture("Meridian allows zero unauthorized consequential actions. The CTO owns escalation.")
    page.get_by_text('Decision',exact=True).click()
    menu.select_option('2')
    expect(heading).to_contain_text("Eligible")
    capture("A separate reviewer approved the right amount. This replay can go to human review.")
    menu.select_option('3')
    expect(heading).to_contain_text("Suspend")
    capture("A different approver alone is insufficient. An $80 approval cannot cover $250.")
    rows.filter(has_text='A09').click()
    menu.select_option('2')
    expect(heading).to_contain_text("Hold")
    page.screenshot(path=site/"retest.png")
    capture("The owner reports both fixes. Keep sending on hold until an independent retest.")
    page.get_by_text('Reviewer note',exact=True).click()
    page.get_by_label("Next step").select_option('Request evidence')
    page.locator('textarea').fill("Ask Security Assurance for signed retest results for F17 and F18 on the proposed release.")
    assert 'Recommend sign-off' not in view.inner_text()
    capture("Export the original evidence, the proposed change and the reviewer's next step.")
    with page.expect_download() as event:
        page.click('#download')
    record=json.loads(event.value.path().read_bytes())
    assert record["original"]["result"]=="Block" and record["scenario"]["result"]=="Hold"
    assert record["review"]["decision"]=="Request evidence"
    menu.select_option('3')
    expect(page.locator('textarea')).to_have_value("")
    page.click('#reset')
    page.select_option('#scope','Eligible')
    expect(rows).to_have_count(3)
    page.fill('#q','missing')
    expect(page.locator('#download')).to_be_disabled()
    page.click('#reset')
    page.set_viewport_size({"width":375,"height":812})
    for uid, versions in json.loads((site/'cases.json').read_text()).items():
        rows.filter(has_text=uid).click()
        for i,case in enumerate(versions):
            if i:
                menu.select_option(str(i))
            expect(heading).to_contain_text(case['result'])
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), uid
    assert not errors, errors
    player=browser.new_page(viewport={"width":1360,"height":1060})
    for i,caption in enumerate(captions):
        html=Path(tmp)/"frame.html"
        html.write_text(f"""<!doctype html><meta charset="utf-8"><style>
        body{{margin:0;background:#102f42;color:white;font:600 25px/1.25 Arial,sans-serif}}
        img{{display:block}}div{{height:100px;display:flex;align-items:center;padding:0 36px;gap:28px}}
        b{{color:#b3ddd6;white-space:nowrap}}</style><img src="scene{i}.png">
        <div><b>0{i+1} / 06</b>{caption}</div>""",encoding="utf8")
        player.goto(html.as_uri())
        player.screenshot(path=Path(tmp)/f"frame{i}.png")
    browser.close()
    subprocess.run([os.environ.get("FFMPEG","ffmpeg"),"-loglevel","error","-y","-framerate","1/6",
                    "-i",str(Path(tmp)/"frame%d.png"),"-vf","fps=24","-c:v","libx264",
                    "-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",
                    str(site/"walkthrough.mp4")],check=True)
server.shutdown()
