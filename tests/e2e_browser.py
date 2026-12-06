"""Browser tests for the static AULD prototypes (v5, v17 and v18) using Playwright + Chrome/Chromium.

Serves the repository over http://127.0.0.1 (random port), logs in with the demo gate whose hint is
printed on the login screen (read at runtime, not stored here), and checks the main flows.
Run:  python3 -I tests/e2e_browser.py        (needs: pip install playwright; a Chrome/Chromium binary)
Screenshots: AULD_SCREENSHOTS=assets/screenshots python3 -I tests/e2e_browser.py
All data in the prototypes are fictional demo records; the demo gate and PIN are client-side only.
"""
import functools
import http.server
import os
import re
import shutil
import threading
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = os.environ.get("AULD_SCREENSHOTS")
PAYLOAD = '<img src=x onerror="window.__xss=(window.__xss||0)+1">'
PHONE = re.compile(r"01[0-9]-?[0-9]{3,4}-?[0-9]{4}")
NETWORK_ONLY = re.compile(r"net::ERR_|Failed to load resource")  # external font CDN may be unreachable

_state = {}


def setUpModule():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    _state["srv"], _state["base"] = srv, f"http://127.0.0.1:{srv.server_address[1]}"
    _state["pw"] = sync_playwright().start()
    exe = os.environ.get("AULD_CHROME") or next((shutil.which(c) for c in ("google-chrome", "chromium", "chromium-browser") if shutil.which(c)), None)
    _state["browser"] = _state["pw"].chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else _state["pw"].chromium.launch()


def tearDownModule():
    _state["browser"].close(); _state["pw"].stop(); _state["srv"].shutdown()


def shot(page, name):
    if SHOTS:
        Path(SHOTS).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS) / f"{name}.png"))


class Base(unittest.TestCase):
    version = "arnd_v17"
    mobile = False

    def setUp(self):
        opts = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) if self.mobile else dict(viewport={"width": 1440, "height": 900})
        self.ctx = _state["browser"].new_context(**opts)
        self.page = self.ctx.new_page()
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.on("console", lambda m: self.errors.append(m.text) if m.type == "error" else None)
        self.page.goto(f"{_state['base']}/{self.version}.html", wait_until="load")

    def tearDown(self):
        self.ctx.close()

    def script_errors(self):
        return [e for e in self.errors if not NETWORK_ONLY.search(e)]

    def login(self, role="admin", user="tester", password=None):
        p = self.page
        hint = re.search(r"힌트:\s*(\S+?)\)", p.evaluate("document.getElementById('loginPw').placeholder")).group(1)
        p.click(f".role-btn[data-role={role}]"); p.fill("#loginId", user)
        p.fill("#loginPw", hint if password is None else password); p.click(".login-btn")
        p.wait_for_function("document.getElementById('loginScreen').style.display==='none'", timeout=5000)
        p.wait_for_timeout(1200)
        p.evaluate("typeof closeWelcomeModal==='function'&&closeWelcomeModal()")
        p.wait_for_timeout(300)

    def active(self):
        return self.page.evaluate("document.querySelector('.page.active')&&document.querySelector('.page.active').id")


class LoginAndPermissions(Base):
    def test_loads_without_script_errors(self):
        self.assertEqual(self.script_errors(), [])
        self.assertTrue(self.page.is_visible("#loginScreen"))
        self.page.wait_for_timeout(1500)  # let the entrance animation finish
        shot(self.page, f"{self.version}_login")

    def test_login_validation_messages(self):
        p = self.page
        p.click(".login-btn"); self.assertIn("역할", p.inner_text("#loginRoleErr"))
        p.click(".role-btn[data-role=admin]"); p.click(".login-btn"); self.assertIn("아이디", p.inner_text("#loginRoleErr"))
        p.fill("#loginId", "x"); p.fill("#loginPw", "wrong-value"); p.click(".login-btn")
        self.assertIn("비밀번호", p.inner_text("#loginRoleErr"))
        self.assertTrue(p.is_visible("#loginScreen"))

    def test_admin_lands_on_dashboard_with_priority_cases(self):
        self.login("admin")
        self.assertEqual(self.active(), "p1")
        self.assertGreater(self.page.evaluate("document.getElementById('priorityList').children.length"), 0)
        self.assertEqual(self.script_errors(), [])

    def test_guardian_cannot_open_admin_pages(self):
        self.login("guardian")
        self.page.evaluate("navigate('p5')")
        self.assertNotEqual(self.active(), "p5")
        self.page.evaluate("navigate('p4')")
        self.assertNotEqual(self.active(), "p4")
        self.assertEqual(self.active(), "p2")

    def test_mid_role_blocks_report_and_settings(self):
        self.login("mid")
        for pg in ("p4", "p5"):
            self.page.evaluate(f"navigate('{pg}')")
            self.assertNotEqual(self.active(), pg)


class V17Flows(Base):
    def test_patient_list_search_and_filter(self):
        self.login("admin"); p = self.page
        p.evaluate("navigate('p2')")
        total = p.evaluate("PATIENTS.length")
        self.assertEqual(p.locator("#tableBody tr").count(), total)
        p.fill("#searchInput", "김")
        expected = p.evaluate("PATIENTS.filter(x=>x.name.includes('김')).length")
        self.assertEqual(p.locator("#tableBody tr").count(), expected)
        p.fill("#searchInput", "ㄱㅇㅎ")  # initial-consonant search
        names = p.locator("#tableBody tr td:first-child").all_inner_texts()
        self.assertTrue(all(re.match(r"^ㄱㅇㅎ", p.evaluate("(n)=>getChosung(n)", n.strip())) or "ㄱㅇㅎ" in p.evaluate("(n)=>getChosung(n)", n.strip()) for n in names))
        p.fill("#searchInput", "존재하지않는이름")
        self.assertIn("🔍", p.inner_text("#tableBody"))  # empty state
        p.fill("#searchInput", ""); p.evaluate("setPatientFilter('warn')")
        flagged = p.evaluate("PATIENTS.filter(x=>x.status!=='normal').length")
        self.assertEqual(p.locator("#tableBody tr").count(), flagged)
        shot(p, f"{self.version}_patient_list")

    def test_detail_report_notice_and_settings_pages(self):
        self.login("admin"); p = self.page
        pid = p.evaluate("PATIENTS.find(x=>x.meds).id")
        p.evaluate(f"onPatientClick({pid})"); p.wait_for_timeout(500)
        self.assertEqual(self.active(), "p3")
        self.assertEqual(p.inner_text("#detailBreadName"), p.evaluate(f"PATIENTS.find(x=>x.id=={pid}).name"))
        shot(p, f"{self.version}_patient_detail")
        for pg, name in (("p4", "report"), ("p6", "notices"), ("p5", "settings"), ("p1", "dashboard")):
            p.evaluate(f"navigate('{pg}')"); p.wait_for_timeout(400)
            self.assertEqual(self.active(), pg)
            shot(p, f"{self.version}_{name}")
        self.assertEqual(self.script_errors(), [])

    def test_pin_gate_for_non_admin_roles(self):
        self.login("mid"); p = self.page
        pid = p.evaluate("PATIENTS.find(x=>x.meds).id")
        p.evaluate(f"onPatientClick({pid})")
        self.assertTrue(p.is_visible("#pwOverlay"))
        self.assertNotEqual(self.active(), "p3")

    def test_theme_persists_after_reload(self):
        self.login("admin"); p = self.page
        p.evaluate("toggleTheme()")
        self.assertTrue(p.evaluate("document.body.classList.contains('dark-mode')"))
        saved = p.evaluate("localStorage.getItem('theme')")
        p.reload(wait_until="load")
        self.assertEqual(p.evaluate("localStorage.getItem('theme')"), saved)
        self.assertTrue(p.evaluate("document.body.classList.contains('dark-mode')"))

    def test_no_phone_numbers_in_rendered_text_or_source(self):
        html = (ROOT / f"{self.version}.html").read_text(encoding="utf-8")
        self.assertEqual(PHONE.findall(html), [])
        self.login("admin")
        pid = self.page.evaluate("PATIENTS.find(x=>x.meds).id")
        self.page.evaluate(f"onPatientClick({pid})")
        self.assertEqual(PHONE.findall(self.page.inner_text("body")), [])

    @unittest.expectedFailure  # v5/v17 KNOWN ISSUE: list heading and dashboard total are hard-coded to 48
    def test_displayed_totals_match_record_count(self):
        self.check_displayed_totals()

    def check_displayed_totals(self):
        self.login("admin"); p = self.page
        total = p.evaluate("PATIENTS.length")
        p.evaluate("navigate('p1')")
        dash = int(re.search(r"(\d+)\s*전체 어르신", p.inner_text("#p1")).group(1))
        p.evaluate("navigate('p2')")
        head = int(re.search(r"전체\s*(\d+)명", p.inner_text("#p2")).group(1))
        self.assertEqual((dash, head), (total, total))

    def test_dashboard_category_counts_follow_the_data(self):
        self.login("admin"); p = self.page
        p.evaluate("navigate('p1')")
        for key, label in (("food", "식습관 주의"), ("sleep", "수면 주의"), ("social", "사회관계 주의")):
            shown = int(re.search(r"(\d+)\s*[^\d\n]*" + label, p.inner_text("#p1")).group(1))
            self.assertEqual(shown, p.evaluate(f"PATIENTS.filter(x=>x['{key}']==='주의').length"), key)

    @unittest.expectedFailure  # v5/v17 KNOWN ISSUE: memos/notices are inserted with innerHTML (see docs/browser-test-report.md)
    def test_user_text_is_escaped(self):
        self.check_user_text_is_escaped()

    def check_user_text_is_escaped(self):
        self.login("admin"); p = self.page
        p.evaluate("window.__xss=0"); p.fill("#memoInput", PAYLOAD); p.evaluate("saveDashMemo()"); p.wait_for_timeout(400)
        self.assertEqual(p.evaluate("window.__xss"), 0)


class V17Mobile(Base):
    mobile = True

    def test_mobile_layout_has_no_horizontal_overflow(self):
        self.login("admin"); p = self.page
        self.assertTrue(p.is_visible(".bnav-item[data-page=p2]"))
        for pg in ("p1", "p2", "p4"):
            p.evaluate(f"navigate('{pg}')"); p.wait_for_timeout(400)
            self.assertLessEqual(p.evaluate("document.documentElement.scrollWidth"), p.evaluate("window.innerWidth") + 1, pg)
        shot(p, f"{self.version}_mobile_dashboard") if self.active() == "p1" else None

    def test_mobile_list_shows_cards_for_mid_role(self):
        self.login("mid"); p = self.page
        p.evaluate("navigate('p2')"); p.wait_for_timeout(300)
        self.assertEqual(p.evaluate("document.getElementById('mobilePatientList').children.length"), p.evaluate("PATIENTS.length"))

    @unittest.expectedFailure  # v5/v17 KNOWN ISSUE: admin sees an empty list on narrow screens until a search/filter runs
    def test_mobile_list_shows_cards_for_admin_role(self):
        self.check_mobile_admin_list()

    def check_mobile_admin_list(self):
        self.login("admin"); p = self.page
        p.evaluate("navigate('p2')"); p.wait_for_timeout(300)
        self.assertGreater(p.evaluate("document.getElementById('mobilePatientList').children.length"), 0)


class V5Mobile(V17Mobile):
    version = "arnd_v5"

    def login(self, role="admin", user="tester", password=None):  # v5 has no welcome modal
        super().login(role, user, password)


class V5Smoke(Base):
    version = "arnd_v5"

    def test_v5_loads_and_admin_flow_works(self):
        self.assertEqual(self.script_errors(), [])
        self.login("admin")
        self.assertEqual(self.active(), "p1")
        self.page.evaluate("navigate('p2')")
        self.assertEqual(self.page.locator("#tableBody tr").count(), self.page.evaluate("PATIENTS.length"))
        shot(self.page, "arnd_v5_dashboard")


class V18Login(LoginAndPermissions):
    version = "arnd_v18"


class V18Flows(V17Flows):
    """v18 fixes: the three v5/v17 known issues pass as regular tests."""
    version = "arnd_v18"

    def test_displayed_totals_match_record_count(self):
        self.check_displayed_totals()

    def test_user_text_is_escaped(self):
        self.check_user_text_is_escaped()

    def test_xss_payload_in_notice_detail_memo_and_timeline_is_inert(self):
        self.login("admin"); p = self.page
        p.evaluate("window.__xss=0")
        p.evaluate("navigate('p6')"); p.evaluate("showNoticeWrite()")
        p.fill("#nf-title", PAYLOAD); p.fill("#nf-body", PAYLOAD)
        p.evaluate("submitNotice()"); p.wait_for_timeout(400)
        p.evaluate("renderNoticeList()"); p.evaluate("renderNoticeBanner()")
        p.evaluate("openNoticeDetail(NOTICES[0].id)")
        pid = p.evaluate("PATIENTS.find(x=>x.meds).id")
        p.evaluate(f"onPatientClick({pid})"); p.wait_for_timeout(400)
        p.fill("#detailMemoInput", PAYLOAD); p.evaluate("saveDetailMemo()"); p.wait_for_timeout(400)
        p.evaluate("renderDetailMemoHistory(CUR_PATIENT)")
        self.assertEqual(p.evaluate("window.__xss"), 0)
        self.assertEqual(p.evaluate("document.querySelectorAll('img[src=x]').length"), 0)
        # the payload is shown as literal text
        p.evaluate("navigate('p6')"); p.evaluate("renderNoticeList()")
        self.assertIn("<img", p.inner_text("#noticeListView"))
        self.assertEqual(self.script_errors(), [])

    def test_esc_helper(self):
        self.assertEqual(self.page.evaluate("esc('<a href=\"x\">&\\'')"), "&lt;a href=&quot;x&quot;&gt;&amp;&#39;")
        self.assertEqual(self.page.evaluate("esc(null)"), "")

    def test_counts_are_derived_from_embedded_data(self):
        self.login("admin"); p = self.page
        html = (ROOT / "arnd_v18.html").read_text(encoding="utf-8")
        self.assertNotIn("전체 48명", html); self.assertNotIn(">43명<", html)
        p.evaluate("PATIENTS.push({id:9999,name:'테스트',gender:'여',age:70,grade:3,room:'999',food:'주의',sleep:'정상',social:'정상',status:'danger',score:90,mealData:[],meds:[],devices:[],memos:[],caregiver:'-',guardian:'-'})")
        total = p.evaluate("PATIENTS.length")
        p.evaluate("navigate('p1')")
        self.assertEqual(p.inner_text("#hv-total"), str(total))
        self.assertEqual(p.inner_text("#hv-warn"), str(p.evaluate("PATIENTS.filter(x=>x.status!=='normal').length")))
        p.evaluate("navigate('p4')")
        normal = p.evaluate("PATIENTS.filter(x=>x.status==='normal').length")
        self.assertIn(f"{normal}명", p.inner_text("#kpiGrid"))
        self.assertIn(f"{normal}명", p.inner_text("#p4"))
        p.evaluate("navigate('p2')")
        self.assertIn(f"전체 {total}명", p.inner_text("#p2").replace("\n", " "))

    def test_demo_auth_is_labelled_as_not_real_security(self):
        notice = self.page.inner_text("#demoAuthNotice")
        self.assertIn("실제 보안 인증이 아니", notice)
        self.assertTrue(self.page.is_visible("#demoAuthNotice"))
        self.login("mid"); p = self.page
        pid = p.evaluate("PATIENTS.find(x=>x.meds).id")
        p.evaluate(f"onPatientClick({pid})")
        self.assertIn("실제 보안 기능이 아닙니다", p.inner_text("#pinDemoNotice"))


class V18Mobile(V17Mobile):
    version = "arnd_v18"

    def test_mobile_list_shows_cards_for_admin_role(self):
        self.check_mobile_admin_list()
        self.page.evaluate("document.getElementById('mobilePatientList').scrollIntoView()"); self.page.wait_for_timeout(4000)
        shot(self.page, "arnd_v18_mobile_admin_list")

    def test_mobile_cards_respect_search_after_navigation(self):
        self.login("admin"); p = self.page
        p.evaluate("navigate('p2')"); p.evaluate("filterPatients('김')"); p.wait_for_timeout(200)
        self.assertEqual(p.evaluate("document.getElementById('mobilePatientList').children.length"),
                         p.evaluate("PATIENTS.filter(x=>x.name.includes('김')).length"))


class VersionDifferences(unittest.TestCase):
    """Runtime check of the function-level differences claimed in docs/version-comparison.md."""

    def test_v17_only_functions(self):
        names = ["openWelcomeModal", "setPatientFilter", "doLogout", "renderTeamPhotoGrid", "saveTeamIntro"]
        res = {}
        for v in ("arnd_v5", "arnd_v17"):
            ctx = _state["browser"].new_context(); pg = ctx.new_page(); pg.goto(f"{_state['base']}/{v}.html")
            res[v] = {n: pg.evaluate(f"typeof {n}==='function'") for n in names}
            res[v]["PATIENTS"] = pg.evaluate("PATIENTS.length"); ctx.close()
        print("\nfunction presence / record count:", res)
        self.assertTrue(all(res["arnd_v17"][n] for n in names))
        self.assertFalse(any(res["arnd_v5"][n] for n in names))

    def test_v18_adds_esc_and_countstats_and_keeps_v17_functions(self):
        res = {}
        for v in ("arnd_v17", "arnd_v18"):
            ctx = _state["browser"].new_context(); pg = ctx.new_page(); pg.goto(f"{_state['base']}/{v}.html")
            res[v] = {n: pg.evaluate(f"typeof {n}==='function'") for n in ("esc", "countStats", "openWelcomeModal", "setPatientFilter", "doLogout")}
            res[v]["PATIENTS"] = pg.evaluate("PATIENTS.length"); ctx.close()
        print("\nv17 vs v18:", res)
        self.assertFalse(res["arnd_v17"]["esc"] or res["arnd_v17"]["countStats"])
        self.assertTrue(res["arnd_v18"]["esc"] and res["arnd_v18"]["countStats"])
        self.assertTrue(all(res["arnd_v18"][n] for n in ("openWelcomeModal", "setPatientFilter", "doLogout")))
        self.assertEqual(res["arnd_v17"]["PATIENTS"], res["arnd_v18"]["PATIENTS"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
