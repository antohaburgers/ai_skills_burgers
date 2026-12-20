---
name: ios-optimization
description: Investigate or improve iPhone and iPad Safari or installed web app behavior involving touch, memory, media or rendering. Skip for desktop-only tuning and native iOS code.
---

# Ios optimization

1. Record iOS version, device, Safari tab vs Home Screen app, input and repeatable steps. Collect baseline timing, errors and memory indicators. Keep simulator, desktop emulation and physical-device observations distinct.
2. Check safe-area insets in portrait and landscape, dynamic viewport sizing and the on-screen keyboard. Exercise taps, scrolling and multitouch with pointer events where supported. Apply touch-action only where the app owns the gesture and preserve browser zoom elsewhere.
3. Detect WebGPU, WebAssembly features and audio behavior at runtime. Provide fallback paths, handle GPU context/device loss and verify headers when using cross-origin isolation for WASM threads. Resume audio after a user gesture and handle backgrounding and interruption.
4. Profile with Safari Web Inspector on the affected device when available. Bound texture, buffers and decode peaks; release resources between navigations and check repeated runs. Test resume after backgrounding, orientation changes and low-memory reloads on hardware when available.
5. Report baseline, observed improvement, fallback behavior and which combinations remain untested.
