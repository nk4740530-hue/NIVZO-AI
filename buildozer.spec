[app]
title = NIVAS AI
package.name = nivasai
package.domain = com.nivas
source.dir = .
source.include_exts = py,kv,png,jpg,json
version = 1.0.0
requirements = python3,kivy==2.3.0,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
p4a.branch = v2024.01.21
[buildozer]
log_level = 2
warn_on_root = 1
