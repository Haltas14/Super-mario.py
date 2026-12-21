[app]
title = Super Py-Bro
package.name = superpybro
package.domain = org.pybro
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1
requirements = python3==3.11.5,hostpython3==3.11.5,cython==0.29.36,pygame==2.6.1
orientation = landscape
fullscreen = 1
android.api = 34
android.minapi = 21
android.ndk = 25b
android.build_tools_version = 34.0.0
android.archs = arm64-v8a
android.accept_sdk_license = True
android.sdk_path = /usr/local/lib/android/sdk
android.ndk_path = /usr/local/lib/android/sdk/ndk/27.3.13750724
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1

