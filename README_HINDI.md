# NIVAS AI – Android APK Project

यह Android app project Kivy + Python में बनाया गया है। इसमें Chat, Math, Image और Video के अलग-अलग tabs हैं।

## जरूरी बात
- यह पूरा शुरुआती source project है, पहले से बना APK नहीं।
- Chat और Math के लिए backend पर OpenAI API key चाहिए।
- Image generation के लिए आपके API account/model में image generation access और billing होना चाहिए।
- Video generation अभी provider-specific adapter के बिना चालू नहीं है। Runway, Google Veo या किसी दूसरे provider की API चुनकर backend route जोड़ना होगा।
- API key को Android app में hard-code न करें। उसे केवल backend की `.env` file में रखें।

## 1. Backend चलाना
Python 3.10+ install करें, फिर:

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
```

`.env` में अपनी API key भरें। फिर:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Production में backend को HTTPS server पर deploy करें। Android app के Settings में उसी server का URL डालें।

## 2. APK बनाना (GitHub Actions)
1. इस ZIP को extract करें।
2. सभी files GitHub repository में upload करें।
3. GitHub में Actions tab खोलें।
4. `NIVAS AI APK Build` workflow चुनें।
5. `Run workflow` दबाएँ।
6. Build पूरा होने पर `NIVAS-AI-APK` artifact डाउनलोड करें।

## 3. Local build
Linux/Ubuntu पर:

```bash
pip install buildozer cython==0.29.36
buildozer android debug
```

APK `bin/` folder में मिलेगा।

## 4. Android app connection
App खोलें → Settings → Backend URL डालें। Emulator पर local backend के लिए default `http://10.0.2.2:8000` है। असली मोबाइल पर अपने computer/server का reachable LAN IP या HTTPS URL डालें।

## Files
- `main.py`: Android app UI
- `backend/main.py`: AI API backend
- `backend/.env.example`: environment variables sample
- `buildozer.spec`: Android build configuration
- `.github/workflows/build-apk.yml`: GitHub Actions APK workflow
