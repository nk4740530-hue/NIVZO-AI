
import os
import json
import base64
import threading
import requests

from io import BytesIO

from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.core.image import CoreImage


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
        id: prompt
        hint_text: "Apna sawal ya prompt likhiye..."
        multiline: True
        size_hint_y: .22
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

        BoxLayout:
            orientation: "vertical"
            size_hint_y: None
            height: max(output.texture_size[1] + dp(30), preview.height + dp(20))
            spacing: dp(8)

            Label:
                id: output
                text: root.output_text
                size_hint_y: None
                height: self.texture_size[1] + dp(30)
                text_size: self.width - dp(16), None
                valign: "top"
                color: (0.92,0.94,0.98,1)
                padding: dp(8), dp(8)

            Image:
                id: preview
                size_hint_y: None
                height: dp(260)
                allow_stretch: True
                keep_ratio: True

    BoxLayout:
        size_hint_y: None
        height: dp(42)

        Button:
            text: "Settings"
            on_release: root.open_settings()

        Button:
            text: "Clear"
            on_release: root.clear_output()


class Root(BoxLayout):
    mode = "chat"
    output_text = StringProperty(
        "NIVAS AI ready. Settings mein backend URL set karein."
    )

    def set_mode(self, mode):
        self.mode = mode
        self.ids.mode_label.text = {
            "chat": "Chat with NIVAS AI",
            "image": "AI Image Generator",
            "video": "AI Video Generator",
            "math": "Math Solver"
        }[mode]

        self.ids.prompt.hint_text = {
            "chat": "Kuch bhi poochhiye...",
            "image": "Example: A beautiful mountain sunset...",
            "video": "Example: A flying eagle...",
            "math": "Math question likhiye..."
        }[mode]

        self.ids.preview.texture = None

    def clear_output(self):
        self.output_text = ""
        self.ids.preview.texture = None

    def submit(self):
        prompt = self.ids.prompt.text.strip()

        if not prompt:
            self.output_text = "Pehle apna prompt likhiye."
            return

        self.ids.preview.texture = None
        self.output_text = "Processing... please wait."

        threading.Thread(
            target=self._request,
            args=(self.mode, prompt),
            daemon=True
        ).start()

    def _request(self, mode, prompt):
        app = App.get_running_app()

        try:
            base = app.backend_url.rstrip("/")

            endpoints = {
                "chat": "/chat",
                "math": "/math",
                "image": "/image",
                "video": "/video"
            }

            payloads = {
                "chat": {"message": prompt},
                "math": {"question": prompt},
                "image": {"prompt": prompt},
                "video": {"prompt": prompt}
            }

            response = requests.post(
                base + endpoints[mode],
                json=payloads[mode],
                timeout=180
            )

            try:
                data = response.json()
            except ValueError:
                data = {"detail": response.text}

            if not response.ok:
                result = data.get("detail", data)
                Clock.schedule_once(
                    lambda dt: setattr(self, "output_text", str(result)),
                    0
                )
                return

            if mode == "image":
                image_url = data.get("image_url")

                if image_url and image_url.startswith("data:"):
                    header, encoded = image_url.split(",", 1)
                    raw_image = base64.b64decode(encoded)

                    mime = header.split(";")[0].replace("data:", "")

                    Clock.schedule_once(
                        lambda dt: self.show_image(raw_image, mime),
                        0
                    )

                    result = data.get("reply", "Image generated successfully!")

                elif image_url and image_url.startswith("http"):
                    image_response = requests.get(
                        image_url,
                        timeout=60
                    )
                    image_response.raise_for_status()
                    raw_image = image_response.content

                    mime = image_response.headers.get(
                        "Content-Type", "image/png"
                    )

                    Clock.schedule_once(
                        lambda dt: self.show_image(raw_image, mime),
                        0
                    )

                    result = data.get("reply", "Image generated successfully!")

                else:
                    result = data.get(
                        "reply",
                        "Image generate nahi hui. Backend response check karein."
                    )

            elif mode == "chat":
                result = data.get("reply") or data.get("answer") or "No reply received."

            elif mode == "math":
                result = data.get("result") or data.get("answer") or "No result received."

            else:
                result = data.get("video_url") or data.get("message") or "Video generation abhi configured nahi hai."

        except Exception as exc:
            result = (
                "Error: " + str(exc) +
                "\nBackend URL aur Render server check karein."
            )

        Clock.schedule_once(
            lambda dt: setattr(self, "output_text", str(result)),
            0
        )

    def show_image(self, raw_image, mime):
        try:
            if "jpeg" in mime or "jpg" in mime:
                ext = "jpg"
            else:
                ext = "png"

            image_data = BytesIO(raw_image)
            texture = CoreImage(image_data, ext=ext).texture

            self.ids.preview.texture = texture
            self.output_text = "Image successfully generated!"

        except Exception as exc:
            self.output_text = "Image display error: " + str(exc)

    def open_settings(self):
        app = App.get_running_app()

        box = BoxLayout(
            orientation="vertical",
            padding=10,
            spacing=8
        )

        field = TextInput(
            text=app.backend_url,
            multiline=False,
            hint_text="https://your-server.onrender.com"
        )

        box.add_widget(
            Label(
                text="Backend URL (API key yahan mat daalein):",
                size_hint_y=None,
                height=35
            )
        )

        box.add_widget(field)

        btn = BoxLayout(
            size_hint_y=None,
            height=45
        )

        popup = Popup(
            title="NIVAS AI Settings",
            content=box,
            size_hint=(.9, .35)
        )

        from kivy.uix.button import Button

        save = Button(text="Save")
        cancel = Button(text="Cancel")

        btn.add_widget(save)
        btn.add_widget(cancel)
        box.add_widget(btn)

        def do_save(*_):
            app.backend_url = field.text.strip().rstrip("/")
            app.save_config()
            popup.dismiss()
            self.output_text = "Backend URL saved."

        save.bind(on_release=do_save)
        cancel.bind(on_release=popup.dismiss)

        popup.open()


class NivasAIApp(App):
    backend_url = "https://nivzo-ai-1.onrender.com"

    def build(self):
        self.title = "NIVAS AI"

        self.config_path = os.path.join(
            self.user_data_dir,
            "settings.json"
        )

        try:
            with open(self.config_path, "r") as f:
                saved = json.load(f)
                self.backend_url = saved.get(
                    "backend_url",
                    self.backend_url
                )
        except Exception:
            pass

        Builder.load_string(KV)
        return Root()

    def save_config(self):
        os.makedirs(self.user_data_dir, exist_ok=True)

        with open(self.config_path, "w") as f:
            json.dump(
                {"backend_url": self.backend_url},
                f
            )


if __name__ == "__main__":
    NivasAIApp().run()
    
