[app]
title = AI Daily Assistant
package.name = aidailyassistant
package.domain = org.yourname
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,db
version = 4.0.0

requirements = python3,kivy==2.2.1,google-genai,speechrecognition,gtts,requests,playsound,certifi,charset-normalizer,idna,urllib3,pyjnius

# ALL permissions — include everything now so you never rebuild again
android.permissions = INTERNET,RECORD_AUDIO,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,CALL_PHONE,READ_CONTACTS,WRITE_CONTACTS,SET_ALARM,POST_NOTIFICATIONS,QUERY_ALL_PACKAGES,CAMERA,SEND_SMS,RECEIVE_SMS,WAKE_LOCK,VIBRATE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,READ_CALL_LOG,FOREGROUND_SERVICE

android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.arch = arm64-v8a
orientation = portrait

[buildozer]
log_level = 2
warn_on_root = 1
