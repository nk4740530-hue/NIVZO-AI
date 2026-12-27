import json
import threading
import requests
from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

KV = r"""
#:import dp kivy.metrics.dp
<Root>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: (0.055, 0.075, 0.12, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: "[b]NIVAS AI[/b]"
        markup: True
        font_size: "26sp"
        size_hint_y: None
        height: dp(48)
        color: (0.35, 0.75, 1, 1)
    Label:
        text: "Chat • Image • Video • Math"
        font_size: "13sp"
        size_hint_y: None
        height: dp(24)
        color: (0.75, 0.8, 0.9, 1)
    BoxLayout:
        size_hint_y: None
        height: dp(44)
        spacing: dp(5)
        Button:
            text: "Chat"
            on_release: root.set_mode("chat")
        Button:
            text: "Image"
            on_release: root.set_mode("image")
        Button:
            text: "Video"
            on_release: root.set_mode("video")
        Button:
            text: "Math"
            on_release: root.set_mode("math")
    Label:
        id: mode_label
        text: "Chat with NIVAS AI"
        size_hint_y: None
        height: dp(28)
        color: (1,1,1,1)
    TextInput:
        id: message
        hint_text: "Apna sawal ya message likhiye..."
        multiline: True
        size_hint_y: .25
        background_color: (0.12, 0.15, 0.21, 1)
        foreground_color: (1,1,1,1)
        hint_text_color: (.65,.68,.75,1)
        padding: dp(12)
    Button:
        text: "Send / Generate"
        size_hint_y: None
        height: dp(48)
        background_color: (0.12, 0.48, 0.85, 1)
        on_release: root.submit()
    ScrollView:
        do_scroll_x: False
        Label:
            id: output
            text: root.output_text
            size_hint_y: None
            height: self.texture_size[1] + dp(30)
            text_size: self.width - dp(16), None
            valign: "top"
            color: (0.92,0.94,0.98,1)
            padding: dp(8), dp(8)
    BoxLayout:
        size_hint_y: None
        height: dp(42)
        Button:
            text: "Settings"
            on_release: root.open_settings()
        Button:
            text: "Clear"
            on_release: root.clear_output()
"""

class Root(BoxLayout):
    mode = "chat"
    output_text = StringProperty("NIVAS AI ready. Settings mein apna backend URL set karein.")

    def set_mode(self, mode):
        self.mode = mode
        self.ids.mode_label.text = {
            "chat": "Chat with NIVAS AI",
            "image": "AI Image Generator",
            "video": "AI Video Generator",
            "math": "Math Solver"
        }[mode]
        self.ids.message.hint_text = {
            "chat": "Kuch bhi poochhiye...",
            "image": "Example: A cinematic sunset over Himalaya...",
            "video": "Example: A 5 second video of a flying eagle...",
            "math": "Math question likhiye..."
        }[mode]

    def clear_output(self):
        self.output_text = ""

    def submit(self):
        message = self.ids.message.text.strip()
        if not prompt:
            self.output_text = "Pehle apna message likhiye."
            return
        self.output_text = "Processing... please wait."
        threading.Thread(target=self._request, args=(self.mode, message), daemon=True).start()

    def _request(self, mode, message):
        app = App.get_running_app()
        try:
            base = app.backend_url.rstrip("/")
            endpoint = {"chat": "/chat", "math": "/math", "image": "/image", "video": "/video"}[mode]
            response = requests.post(base + endpoint, json={"prompt": prompt}, timeout=180)
            data = response.json()
            if not response.ok:
                result = data.get("detail", data)
            elif mode == "image":
                result = data.get("image_url") or data.get("message") or json.dumps(data, ensure_ascii=False)
            elif mode == "video":
                result = data.get("video_url") or data.get("message") or json.dumps(data, ensure_ascii=False)
            else:
                result = data.get("answer", json.dumps(data, ensure_ascii=False))
        except Exception as exc:
            result = "Connection error: " + str(exc) + "\nSettings mein sahi backend URL daalein aur server chalu rakhein."
        Clock.schedule_once(lambda dt: setattr(self, "output_text", str(result)), 0)

    def open_settings(self):
        app = App.get_running_app()
        box = BoxLayout(orientation="vertical", padding=10, spacing=8)
        field = TextInput(text=app.backend_url, multiline=False, hint_text="https://your-server.example.com")
        box.add_widget(Label(text="Backend URL (API key app mein mat daalein):", size_hint_y=None, height=35))
        box.add_widget(field)
        btn = BoxLayout(size_hint_y=None, height=45)
        popup = Popup(title="NIVAS AI Settings", content=box, size_hint=(.9,.35))
        from kivy.uix.button import Button
        save = Button(text="Save")
        cancel = Button(text="Cancel")
        btn.add_widget(save); btn.add_widget(cancel); box.add_widget(btn)
        def do_save(*_):
            app.backend_url = field.text.strip().rstrip("/")
            app.save_config()
            popup.dismiss()
            self.output_text = "Backend URL saved."
        save.bind(on_release=do_save)
        cancel.bind(on_release=popup.dismiss)
        popup.open()

class NivasAIApp(App):
    https://nivzo-ai-1.onrender.com

    def build(self):
        self.title = "NIVAS AI"
        self.config_path = os.path.join(self.user_data_dir, "settings.json")
        try:
            with open(self.config_path, "r") as f:
                self.backend_url = json.load(f).get("backend_url", self.backend_url)
        except Exception:
            pass
        Builder.load_string(KV)
        return Root()

    def save_config(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        with open(self.config_path, "w") as f:
            json.dump({"backend_url": self.backend_url}, f)

if __name__ == "__main__":
    NivasAIApp().run()
