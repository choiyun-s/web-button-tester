"""웹페이지 버튼 동작 확인용 간단한 GUI 테스트 도구."""

from __future__ import annotations

import queue
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk
from typing import Any

from playwright.sync_api import Browser, Page, Playwright, sync_playwright

RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
APP_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
SAMPLE_PAGE_URI = (RESOURCE_DIR / "sample_test_page.html").as_uri()
SCREENSHOT_DIR = APP_DIR / "screenshots"


def find_target_locator(page: Page, button_text: str):
    """Find a visible button or clickable text element matching button_text."""
    role_button = page.get_by_role("button", name=button_text, exact=True)
    if role_button.count() > 0:
        for i in range(role_button.count()):
            candidate = role_button.nth(i)
            if candidate.is_visible():
                return candidate, "role=button"

    exact_text = page.get_by_text(button_text, exact=True)
    if exact_text.count() > 0:
        for i in range(exact_text.count()):
            candidate = exact_text.nth(i)
            if candidate.is_visible():
                return candidate, "text-exact"

    return None, None


class PlaywrightWorker:
    """Runs Playwright operations on a dedicated thread."""

    def __init__(self, event_queue: queue.Queue[tuple[str, Any]]) -> None:
        self.event_queue = event_queue
        self.cmd_queue: queue.Queue[tuple[str, dict[str, Any]]] = queue.Queue()
        self.stop_event = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._page: Page | None = None

    def start(self) -> None:
        self._thread.start()

    def send(self, action: str, **kwargs: Any) -> None:
        self.cmd_queue.put((action, kwargs))

    def _emit(self, kind: str, payload: Any) -> None:
        self.event_queue.put((kind, payload))

    def _log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._emit("log", f"[{timestamp}] {message}")

    def _launch_browser(self) -> Browser:
        assert self._playwright is not None
        last_error: Exception | None = None
        for channel in (None, "msedge", "chrome"):
            try:
                if channel is None:
                    return self._playwright.chromium.launch(headless=False)
                return self._playwright.chromium.launch(channel=channel, headless=False)
            except Exception as exc:
                last_error = exc
        raise RuntimeError(
            "실행 가능한 브라우저(Chromium, Edge, Chrome)를 찾지 못했습니다."
        ) from last_error

    def _ensure_browser(self) -> Page:
        if self._playwright is None:
            self._playwright = sync_playwright().start()
        if self._browser is None or not self._browser.is_connected():
            self._browser = self._launch_browser()
            self._page = None
        if self._page is None or self._page.is_closed():
            context = self._browser.new_context(viewport={"width": 1280, "height": 850})
            self._page = context.new_page()
        return self._page

    def _close_browser(self) -> None:
        if self._browser is not None:
            try:
                self._browser.close()
            except Exception:
                pass
            self._browser = None
            self._page = None
        if self._playwright is not None:
            try:
                self._playwright.stop()
            except Exception:
                pass
            self._playwright = None

    def _handle_open(self, url: str) -> None:
        if not url:
            self._log("실패: 접속할 URL을 입력해 주세요.")
            return
        if not url.startswith(("http://", "https://", "file://")):
            url = "https://" + url

        page = self._ensure_browser()
        self._log(f"페이지 이동 중: {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        self._log(f"브라우저 준비 완료 (제목: {page.title() or '제목 없음'})")

    def _handle_reload(self) -> None:
        if self._page is None or self._page.is_closed():
            self._log("먼저 [1. 브라우저 열기]를 눌러 주세요.")
            return
        self._page.reload(wait_until="domcontentloaded", timeout=30000)
        self._log("현재 페이지를 새로고침했습니다.")

    def request_stop(self) -> None:
        self.stop_event.set()

    def _run_single_click(self, button_text: str, save_screenshots: bool = True) -> tuple[bool, str]:
        page = self._page
        assert page is not None

        locator, match_mode = find_target_locator(page, button_text)
        if locator is None:
            if save_screenshots:
                SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                fail_path = SCREENSHOT_DIR / f"fail_{stamp}.png"
                page.screenshot(path=str(fail_path))
                return False, f"화면에서 '{button_text}' 버튼을 찾지 못했습니다 (스크린샷: {fail_path.name})."
            return False, f"화면에서 '{button_text}' 버튼을 찾지 못했습니다."

        if not locator.is_enabled():
            return False, f"'{button_text}' 버튼을 찾았지만 비활성화 상태입니다."

        box = locator.bounding_box()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if save_screenshots:
            SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            before_path = SCREENSHOT_DIR / f"before_{stamp}.png"
            page.screenshot(path=str(before_path))

        locator.click(timeout=5000)
        page.wait_for_timeout(300)

        if save_screenshots:
            after_path = SCREENSHOT_DIR / f"after_{stamp}.png"
            page.screenshot(path=str(after_path))
            shot_note = f", 스크린샷: {before_path.name} -> {after_path.name}"
        else:
            shot_note = ""

        pos_info = (
            f"x={int(box['x'])}, y={int(box['y'])}"
            if box
            else "좌표 없음"
        )
        return True, f"클릭 성공 ({match_mode}, {pos_info}{shot_note})"

    def _handle_test_click(self, button_text: str) -> None:
        if self._page is None or self._page.is_closed():
            self._log("먼저 [1. 브라우저 열기]를 눌러 주세요.")
            return
        if not button_text:
            self._log("실패: 찾을 버튼 글자를 입력해 주세요.")
            return

        ok, detail = self._run_single_click(button_text, save_screenshots=True)
        prefix = "성공" if ok else "실패"
        self._log(f"{prefix}: {detail}")
        self._log(f"현재 URL: {self._page.url}")

    def _handle_repeat_test(self, button_text: str, count: int) -> None:
        if self._page is None or self._page.is_closed():
            self._log("먼저 [1. 브라우저 열기]를 눌러 주세요.")
            return
        if not button_text:
            self._log("실패: 찾을 버튼 글자를 입력해 주세요.")
            return

        self.stop_event.clear()
        self._emit("repeat_running", True)
        success_count = 0
        fail_count = 0
        completed = 0

        self._log(f"순차 반복 테스트 시작: '{button_text}' 버튼 총 {count}회")
        try:
            for idx in range(1, count + 1):
                if self.stop_event.is_set():
                    self._log("사용자 요청으로 반복 테스트를 중지했습니다.")
                    break

                self._page.reload(wait_until="domcontentloaded", timeout=30000)
                self._page.wait_for_timeout(300)

                ok, detail = self._run_single_click(button_text, save_screenshots=(idx == 1))
                completed += 1
                if ok:
                    success_count += 1
                    self._log(f"[{idx}/{count}] 성공 - {detail}")
                else:
                    fail_count += 1
                    self._log(f"[{idx}/{count}] 실패 - {detail}")
                    if idx != 1:
                        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
                        fail_path = SCREENSHOT_DIR / f"fail_iter_{idx}_{datetime.now().strftime('%H%M%S')}.png"
                        self._page.screenshot(path=str(fail_path))

                if idx < count and not self.stop_event.is_set():
                    self._page.wait_for_timeout(500)
        finally:
            self._emit("repeat_running", False)

        self._log(
            f"반복 테스트 요약: 총 {completed}회 실행 / 성공 {success_count}회 / 실패 {fail_count}회"
        )

    def _run(self) -> None:
        while True:
            action, kwargs = self.cmd_queue.get()
            if action == "quit":
                self._close_browser()
                break
            try:
                self._emit("busy", True)
                if action == "open":
                    self._handle_open(kwargs["url"])
                elif action == "reload":
                    self._handle_reload()
                elif action == "test_click":
                    self._handle_test_click(kwargs["button_text"])
                elif action == "repeat_test":
                    self._handle_repeat_test(kwargs["button_text"], kwargs["count"])
                elif action == "close":
                    self._close_browser()
                    self._log("브라우저를 닫았습니다.")
            except Exception as exc:
                self._log(f"오류 발생: {exc}")
            finally:
                self._emit("busy", False)


class TesterApp:
    """Simple Tkinter UI for running single-click DOM button tests."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("웹 버튼 동작 테스트 도구")
        self.root.geometry("680x500")
        self.root.minsize(600, 440)

        self.event_queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self.worker = PlaywrightWorker(self.event_queue)
        self.worker.start()

        self.url_var = tk.StringVar(value=SAMPLE_PAGE_URI)
        self.btn_text_var = tk.StringVar(value="참여")
        self.repeat_count_var = tk.StringVar(value="5")
        self._buttons: list[ttk.Button] = []
        self._stop_btn: ttk.Button | None = None

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_exit)
        self.root.after(100, self._poll_events)

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text="1) 테스트할 웹사이트 주소를 입력하고 [브라우저 열기]를 누르세요.\n"
            "2) 로그인이 필요하면 열린 브라우저에서 직접 로그인한 뒤 [버튼 찾아서 클릭]을 누르세요.",
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 12))

        form = ttk.Frame(frame)
        form.pack(fill=tk.X, pady=(0, 10))
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="웹사이트 주소(URL):").grid(row=0, column=0, sticky=tk.W, padx=(0, 8), pady=4)
        ttk.Entry(form, textvariable=self.url_var).grid(row=0, column=1, sticky=tk.EW, pady=4)

        ttk.Label(form, text="찾을 버튼 글자:").grid(row=1, column=0, sticky=tk.W, padx=(0, 8), pady=4)
        ttk.Entry(form, textvariable=self.btn_text_var, width=24).grid(row=1, column=1, sticky=tk.W, pady=4)

        ttk.Label(form, text="반복 횟수 (1~100):").grid(row=2, column=0, sticky=tk.W, padx=(0, 8), pady=4)
        ttk.Entry(form, textvariable=self.repeat_count_var, width=10).grid(row=2, column=1, sticky=tk.W, pady=4)

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill=tk.X, pady=(4, 12))

        open_btn = ttk.Button(btn_row, text="1. 브라우저 열기", command=self._on_open)
        test_btn = ttk.Button(btn_row, text="2. 1회 클릭 테스트", command=self._on_test_click)
        repeat_btn = ttk.Button(btn_row, text="3. 순차 반복 테스트", command=self._on_repeat_test)
        self._stop_btn = ttk.Button(btn_row, text="중지", command=self._on_stop, state=tk.DISABLED)
        reload_btn = ttk.Button(btn_row, text="새로고침", command=self._on_reload)
        close_btn = ttk.Button(btn_row, text="브라우저 닫기", command=self._on_close)

        for btn in (open_btn, test_btn, repeat_btn, reload_btn, close_btn):
            btn.pack(side=tk.LEFT, padx=(0, 6))
            self._buttons.append(btn)
        self._stop_btn.pack(side=tk.LEFT, padx=(0, 6))

        ttk.Label(frame, text="테스트 결과 로그:").pack(anchor=tk.W)
        self.log_box = scrolledtext.ScrolledText(frame, height=16, state=tk.DISABLED, font=("Consolas", 9))
        self.log_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        self._append_log("준비 완료. 기본값으로 샘플 테스트 페이지가 입력되어 있습니다.")

    def _append_log(self, text: str) -> None:
        self.log_box.configure(state=tk.NORMAL)
        self.log_box.insert(tk.END, text + "\n")
        self.log_box.see(tk.END)
        self.log_box.configure(state=tk.DISABLED)

    def _set_busy(self, busy: bool) -> None:
        state = tk.DISABLED if busy else tk.NORMAL
        for btn in self._buttons:
            btn.configure(state=state)

    def _on_open(self) -> None:
        self.worker.send("open", url=self.url_var.get().strip())

    def _on_reload(self) -> None:
        self.worker.send("reload")

    def _on_test_click(self) -> None:
        self.worker.send("test_click", button_text=self.btn_text_var.get().strip())

    def _on_repeat_test(self) -> None:
        raw = self.repeat_count_var.get().strip()
        try:
            count = int(raw)
        except ValueError:
            messagebox.showwarning("입력 오류", "반복 횟수는 1~100 사이의 숫자로 입력해 주세요.")
            return
        if not 1 <= count <= 100:
            messagebox.showwarning("입력 오류", "반복 횟수는 1~100 사이만 입력할 수 있습니다.")
            return
        self.worker.send("repeat_test", button_text=self.btn_text_var.get().strip(), count=count)

    def _on_stop(self) -> None:
        self.worker.request_stop()

    def _on_close(self) -> None:
        self.worker.send("close")

    def _on_exit(self) -> None:
        self.worker.request_stop()
        self.worker.send("quit")
        self.root.destroy()

    def _poll_events(self) -> None:
        while not self.event_queue.empty():
            kind, payload = self.event_queue.get_nowait()
            if kind == "log":
                self._append_log(payload)
            elif kind == "busy":
                self._set_busy(bool(payload))
            elif kind == "repeat_running":
                if self._stop_btn is not None:
                    self._stop_btn.configure(state=tk.NORMAL if payload else tk.DISABLED)
        self.root.after(100, self._poll_events)


def main() -> None:
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        messagebox.showerror("실행 오류", f"GUI 창을 열 수 없습니다: {exc}")
        return
    TesterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
