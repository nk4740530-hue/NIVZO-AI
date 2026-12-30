import os
import json
import threading
import requests

from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout


BACKEND_URL = "https://nivzo-ai-1.onrender.com"


KV = """
#:import dp kivy.metrics.dp

<Root>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(10)

    canvas.before:
        Color:
            rgba: (0.055, 0.075, 0.12, 1)
        Rectangle:
            pos: self.pos
            size: self.size

    Label:
        text: "[b]NIVAS AI[/b]"
        markup: True
        font_size: "27sp"
        color: (0.35, 0.75, 1, 1)
        size_hint_y: None
        height: dp(55)

    Label:
        text: "Your AI Assistant"
        font_size: "14sp"
        color: (0.75, 0.8, 0.9, 1)
        size_hint_y: None
        height: dp(25)

    ScrollView:
        do_scroll_x: False
        Label:
            id: output
            text: root.output_text
            size_hint_y: None
            height: max(self.texture_size[1] + dp(35), dp(100))
            text_size: self.width - dp(20), None
            valign: "top"
            halign: "left"
            color: (0.95, 0.96, 1, 1)
            padding: dp(10), dp(10)

    TextInput:
        id: prompt
        hint_text: "Apna sawal likhiye..."
        multiline: True
        size_hint_y: None
        height: dp(110)
        background_color: (0.12, 0.15, 0.21, 1)
        foreground_color: (1, 1, 1, 1)
        hint_text_color: (0.65, 0.68, 0.75, 1)
        padding: dp(12)

    Button:
        text: "Send"
        size_hint_y: None
        height: dp(52)
        background_color: (0.12, 0.48, 0.85, 1)
        on_release: root.submit()

    Button:
        text: "New Chat / Clear"
        size_hint_y: None
        height: dp(45)
        on_release: root.clear_output()
"""


class Root(BoxLayout):

    output_text = StringProperty(
        "Namaste! Main NIVAS AI hoon. "
        "Mujhse koi bhi sawal poochhiye."
    )

    def submit(self):

        prompt = self.ids.prompt.text.strip()

        if not prompt:
            self.output_text = "Pehle apna sawal likhiye."
            return

        self.output_text += (
            "\n\nAap: " + prompt +
            "\n\nNIVAS AI: Soch raha hoon..."
        )

        self.ids.prompt.text = ""

        threading.Thread(
            target=self._request,
            args=(prompt,),
            daemon=True
        ).start()

    def _request(self, prompt):

        try:

            response = requests.post(
                BACKEND_URL + "/chat",
                json={"message": prompt},
                timeout=180
            )

            try:
                data = response.json()
            except ValueError:
                data = {}

            if not response.ok:

                result = data.get(
                    "detail",
                    "Server Error: " + str(response.status_code)
                )

            else:

                result = data.get(
                    "reply",
                    "AI ne jawab nahi diya."
                )

        except Exception as exc:

            result = "Connection Error: " + str(exc)

        Clock.schedule_once(
            lambda dt: self.show_answer(result),
            0
        )

    def show_answer(self, result):

        self.output_text += "\n\nNIVAS AI: " + str(result)

    def clear_output(self):

        self.output_text = (
            "New Chat started. NIVAS AI se sawal poochhiye."
        )

        self.ids.prompt.text = ""


class NivasAIApp(App):

    def build(self):

        self.title = "NIVAS AI"

        Builder.load_string(KV)

        return Root()


if __name__ == "__main__":
    NivasAIApp().run()
