"""Run on the instrumented CI build only. No inspector is bundled in production."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from time import monotonic
from playwright.sync_api import sync_playwright


def run(browser, url):
    page = browser.new_page(viewport={"width": 1000, "height": 680})
    page.set_default_timeout(45000)
    page.on("pageerror", lambda e: print("Browser error", e))
    page.on("console", lambda m: print(m.type, m.text[:200]) if m.type=="error" else None)
    page.route("https://**/*", lambda route: route.abort())
    page.goto(url)
    canvas = page.locator(".is-ready #mask-canvas")
    canvas.wait_for()
    assert page.locator(".site-header nav a").count()==8
    assert page.locator("main a:visible, main p:visible, footer:visible").count()==0
    inspect = lambda: page.evaluate("window.inspectMask()")
    def wait_until(predicate):
        deadline = monotonic()+40
        while monotonic()<deadline:
            if predicate(inspect()):
                return
            page.wait_for_timeout(80)
        raise AssertionError(inspect())

    for width,height in [(320,480),(375,812),(768,1024),(1360,800),(844,390),(1000,680)]:
        page.set_viewport_size({"width":width,"height":height})
        box = canvas.bounding_box()
        print("Mask layout",width,height,box,flush=True)
        assert abs(box["width"]-box["height"])<1, box
        assert abs(box["x"]+box["width"]/2-width/2)<2
        assert box["y"]+box["height"]<=height+1
        assert page.evaluate("document.documentElement.scrollWidth")<=width
    page.locator('nav a[href="/#integrity"]').click()
    page.locator("#integrity").wait_for()
    assert page.locator("#integrity a").count()==4 and not canvas.is_visible()
    page.go_back()
    canvas.wait_for()
    # Drive the real pointer capture pipeline. Use a short synthetic move during
    # capture so GPU speed on the runner cannot change the release velocity.
    box = canvas.bounding_box()
    x,y = (box[k]+box[d]/2 for k,d in (("x","width"),("y","height")))
    page.mouse.move(x,y)
    page.mouse.down()
    assert inspect()["drag"]
    page.evaluate("""() => {
      const c = document.querySelector('canvas');
      const fire = (type, x, y, time) => {
        const ev = new PointerEvent(type,{pointerId:window.inspectMask().pointerId, clientX:x, clientY:y, isPrimary:true});
        Object.defineProperty(ev, 'timeStamp', { value:time });
        c.dispatchEvent(ev);
      };
      const t = performance.now()+200;
      fire('pointermove',410,300,t);
      fire('pointermove',560,390,t+70);
      fire('pointerup',560,390,t+75);
    }""")
    page.mouse.up()
    state = inspect()
    assert state["speed"] and state["speed"]>0, state
    page.mouse.down()
    held = inspect()
    assert held["drag"] and not held["coast"]
    page.wait_for_timeout(160)
    assert held["q"]==inspect()["q"]
    page.mouse.move(x-80,y+60)
    assert held["q"]!=inspect()["q"]
    page.mouse.up()
    wait_until(lambda s: not s["coast"] and not s["drag"])
    q = inspect()["q"]
    assert abs(q[0])+abs(q[2])<1e-6
    wait_until(lambda s: s["q"][1]!=q[1])
    print("Idle rotation restored",flush=True)
    canvas.focus()
    page.keyboard.press("Space")
    assert inspect()["paused"]
    page.keyboard.press("Space")
    assert not inspect()["paused"]
    page.emulate_media(reduced_motion="reduce")
    wait_until(lambda s: s["paused"])
    page.keyboard.press("ArrowDown")
    still = inspect()["q"]
    page.wait_for_timeout(300)
    assert still==inspect()["q"]
    page.close()


if __name__=="__main__":
    server = ThreadingHTTPServer(("127.0.0.1",0),SimpleHTTPRequestHandler)
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel="chrome",args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
            run(browser,f"http://127.0.0.1:{server.server_port}/")
            browser.close()
    finally:
        server.shutdown()
