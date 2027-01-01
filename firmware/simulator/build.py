#!/usr/bin/env python3
"""Builds firmware/simulator.html: the real firmware logic, compiled for the browser. Needs clang and wasm-ld (brew install lld)."""
import base64, os, subprocess, tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); c = "../components/lms/"
with tempfile.TemporaryDirectory() as t:
    subprocess.check_call(["clang++", "--target=wasm32", "-std=c++17", "-Os", "-nostdlib", "-fno-builtin", "-fno-exceptions", "-fno-rtti", "-fno-threadsafe-statics", "-fvisibility=hidden", "-Wl,--no-entry", "-Wl,--export-dynamic", "-Wl,-z,stack-size=65536", "-o", t+"/a.wasm", "sim.cpp", c+"lms_box.cpp", c+"lms_ui.cpp", c+"lms_ui_draw.cpp", c+"lms_base.cpp", c+"lms_words.cpp"])
    w = open(t+"/a.wasm", "rb").read()
page = open("page.html", encoding="utf-8").read(); assert page.count("@WASM@") == 1
open("../simulator.html", "w", encoding="utf-8").write(page.replace("@WASM@", base64.b64encode(w).decode())); print(f"simulator.html, firmware {len(w)//1024} KB")
