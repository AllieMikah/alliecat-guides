---
title: "OBS Studio Video, Window & Display Capture Sources: Troubleshooting Guide"
date: "2026-12-17"
lane: "07"
slug: "obs-studio-video-window-display-capture-sources-troubleshooting-guide"
author: "AllieCat Productions"
description: "Fix OBS Studio black screens and blank sources: pick the right Video, Window, or Display Capture source and then tune its documented properties."
tags: ["obs-studio", "video-capture", "window-capture", "display-capture", "troubleshooting", "streaming"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio Video, Window & Display Capture Sources: Troubleshooting Guide

Three OBS Studio source types cover almost every capture job: Video Capture Device for webcams and capture cards, Window Capture for one specific window, and Display Capture for a whole monitor. Each has its own property set, and most "black screen" and "blank source" reports trace back to a property that was never tuned or a capture method mismatch. This guide walks through the documented settings for each source, gives a copy-paste triage checklist, and maps the common failure modes to fixes.

One documented caveat first: the OBS knowledge base pages behind this guide carry their own banner, dated 2022-01-11 on all three pages:

> The OBS knowledge base is still currently a work in progress. While it is publicly accessible, we ask that you avoid linking users to any knowledge base pages at this time.

Treat the pages as reference documentation, not as a promise of future layout.

## Quick Copy-Paste Summary / Deliverable

Capture-source selection and triage checklist:

```text
1. Webcam or capture card?
   -> Video Capture Device source
   -> If nothing displays: set Resolution/FPS Type to Custom, then pick a
      resolution and FPS the device actually supports
2. One specific application window?
   -> Window Capture source
   -> If blank: check Window Match Priority and the window title
   -> If a hardware-accelerated window renders black: switch Capture Method
3. Whole monitor?
   -> Display Capture source (one per display; reference it from other
      scenes instead of adding a second one)
4. Stutter during playback?  -> set Buffering to Enable
5. Delay from the device?    -> set Buffering to Disable
6. Camera audio missing?     -> check Audio Output Mode (Capture Only vs
   Output desktop audio) and the linked audio device
```

Key defaults worth remembering, all documented on the source pages:

```text
Video Capture Device (Windows)
  Resolution/FPS Type: Device Default   (set to Custom if detected values fail)
  Video Format:        Any              (e.g. MJPEG or XRGB)
  Buffering:           Auto-Detect
  Deactivate when not showing: Off
  Audio Output Mode:   Capture Only, or Output desktop audio
  Flip Vertically:     Off
  Apply rotation data from the camera (if any): On

Window Capture (Windows)
  Capture Method:           Automatic  (BitBlt is less efficient but may help
                                        with certain programs)
  Window Match Priority:    Match title, otherwise find window of the same type
  Capture Cursor:           On
  Client Area:              On   (shown when the method is Windows 10)
  Multi-Adapter Compatibility: Off  (shown when the method is Window 7 BitBlt)

Display Capture
  Display:    Display 1/(0,0)
  Show Cursor: On
  Crop (macOS): Off
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Video Capture Device (webcams and capture cards)

The OBS documentation states: "These source types are generally used to add webcams and capture cards." and "The Video Capture Device Source allows you to add a variety of video devices, including but not limited to webcams and capture cards."

On Windows the driver requirement is explicit: "On Windows, for a device to work with OBS the drivers needs to support DirectShow output. Since DirectShow is the standard output format for Windows, there's a good chance that this is what your device outputs. All major webcams and capture cards support DirectShow and will work with OBS."

To add the device: "To add your device, simply add the Source, open the properties and select your device from the Device drop down list."

Properties that matter for troubleshooting:

- **Resolution/FPS Type** (default `Device Default`): "Specifies the resolution and framerate combination. These are detected from the device. If they don't work, set this to Custom."
- **Resolution / FPS**: "Sets the base resolution for the video device. If the device does not support the resolution, the source will not display anything" -- the same rule applies to FPS. A device that silently shows nothing is usually reporting a mode it cannot actually deliver.
- **Video Format** (default `Any`): "Sets the preferred format if your device supports multiple video output formats (such as MJPEG or XRGB)."
- **Color Space / Color range** (both default `Default`): specify what the device outputs in.
- **Buffering** (default `Auto-Detect`): "If set to Enable, turns buffering on which can help if you are getting stuttering during playback. If set to Disable, turns buffering off which can help if you are experiencing a delay on the device."
- **Deactivate when not showing** (default `Off`): "Frees up resources by deactivating the device when it is hidden/not on the current scene. If switching to a scene that shows it again, there may be a small period of time where it is not showing while it reloads."
- **Audio Output Mode**: "You can set to Capture Only (meaning you will not hear, without Audio Monitoring), or Output desktop audio (DirectSound/WaveOut). Enabling desktop output will send the device's audio out through your system default device."
- **Use custom audio device** (default `Off`): "Specifies that a separate audio device will be linked to your video device. For instance, useful if you want to use an external microphone on a webcam and want to tie the audio directly to the source itself."
- **Configure Video**: "Open any driver configuration utilities. For example, with a Logitech webcam it will open the Logitech camera configuration software for enabling custom options like facial tracking. With a capture card, it might open the options to configure the input resolution and FPS."

Linux users get the V4L2 variant instead: it adds an **Input** property, defaults **Video Format** to `YUYV 4:2:2`, keeps **Resolution** and **Frame Rate** at `Leave Unchanged`, defaults **Buffering** to `On`, and adds **Frames Until Timeout** with a value of `5`.

For Blackmagic capture cards there is a dedicated source: "The Blackmagic Device source allows you to add a variety of Blackmagic Design capture cards, using their provided developer SDK to ensure the best possible compatibility." Its **Use Buffering** property "can help with issues on systems with low resources available or a device with bad drivers/other hardware issues."

### Step 2: Window Capture (one specific window)

The documented advantage: "Window Capture allows you to capture a specific window and its contents. The advantages to using this source over Display Capture is that only the selected window will be shown, even if there are other windows in front of it."

Windows properties:

- **Window**: specifies the window to capture.
- **Capture Method** (default `Automatic`): "Specifies the capture method to use. BitBlt is less efficient but may help with certain programs."
- **Window Match Priority** (default `Match title, otherwise find window of the same type`): "Specifies the means by which to detect the window to capture if the previously-captured window cannot be found. If Window title must match is selected, the source will be blank until the original window (or one with the same title) is found."
- **Capture Cursor** (default `On`): whether to capture the mouse cursor.
- **Multi-Adapter Compatibility** (default `Off`): "Shows when the method is Window 7 BitBlt."
- **Client Area** (default `On`): "Shows when the method is Windows 10."

One documented Windows note: "Disabling the Desktop Window Manager (DWM), sometimes called Aero, can interfere with the correct operation of this source on Windows 7 or later."

On macOS, Window Capture is deprecated on macOS 13.0 or newer ("use macOS Screen Capture instead") and documented as available on macOS 10.15 - 12.6. The macOS performance note says: "In the current version of OBS Studio for macOS, Window Capture is not as performant as on other platforms. For a smooth capture experience, use Display Capture instead."

Linux users get Window Capture (Xcomposite) with **Crop Top/Left/Right/Bottom** (default `0/0/0/0`), **Swap red and blue** (default `Off`), and **Lock X server when capturing** (default `Off`).

### Step 3: Display Capture (whole monitor)

The documented scope: "Display Capture is used to capture your entire monitor."

The one-per-display rule, verbatim: "You can only add one Display Capture source per display. If you need your display in multiple scenes, make sure to add references to the existing Display Capture Source rather than created a new source."

Properties:

- **Display** (default `Display 1/(0,0)`): the display to be captured.
- **Show Cursor** (default `On`): whether to capture the mouse cursor.
- **Crop (macOS)** (default `Off`): "Sets the area of the display to crop. This option can automatically crop to the bounds of a window; however, unlike Window Capture, any windows that overlap the area will still be captured."

On macOS 13.0+, macOS Screen Capture replaces Display Capture. Its **Method** property ("The capture method you want to use") defaults to `Display Capture` and carries three modes -- Display Capture, Application Capture, and Window Capture -- matching the reference table below, each with its own picker: **Display** ("The display to capture (Display Capture / Application Capture)"), **Application** ("The application to capture (Application Capture)"), and **Window** ("The window to capture (Window Capture)"). The remaining properties are **Show windows with empty names** (default `Off`), **Show fullscreen and hidden windows / applications** (default `Off`), and **Show cursor** (default `On`).

On Linux, Screen Capture (XSHM) offers **Screen**, **Capture Cursor** (default `On`), and **Crop Top/Left/Right/Bottom** (default `0/0/0/0`). Screen Capture (PipeWire) is the Wayland option -- the page states simply: "Requires Wayland."

## Source Properties & Capture-Method Reference Table

| Source | Property | Default | What the docs say |
|---|---|---|---|
| Video Capture Device | Device | - | Select your device from the Device drop down list |
| Video Capture Device | Resolution/FPS Type | Device Default | Detected from the device; set to Custom if they don't work |
| Video Capture Device | Video Format | Any | Preferred format if the device supports multiple (e.g. MJPEG or XRGB) |
| Video Capture Device | Buffering | Auto-Detect | Enable helps stuttering; Disable helps device delay |
| Video Capture Device | Deactivate when not showing | Off | Frees resources when hidden; brief reload gap when switching back |
| Video Capture Device | Audio Output Mode | - | Capture Only (no audio without monitoring) or Output desktop audio |
| Video Capture Device (V4L2) | Video Format | YUYV 4:2:2 | Linux variant; adds Input; Frames Until Timeout = 5 |
| Blackmagic Device | Use Buffering | - | Helps on low-resource systems or bad drivers |
| Window Capture | Capture Method | Automatic | BitBlt is less efficient but may help with certain programs |
| Window Capture | Window Match Priority | Match title, otherwise find window of the same type | Source stays blank until the window (or same title) is found |
| Window Capture | Capture Cursor | On | Capture the mouse cursor or not |
| Window Capture | Client Area | On | Shown when the method is Windows 10 |
| Window Capture | Multi-Adapter Compatibility | Off | Shown when the method is Window 7 BitBlt |
| Window Capture (Xcomposite) | Crop Top/Left/Right/Bottom | 0/0/0/0 | Linux; also Swap red and blue, Lock X server when capturing |
| Display Capture | Display | Display 1/(0,0) | One Display Capture source per display |
| Display Capture | Show Cursor | On | Capture the mouse cursor or not |
| Display Capture | Crop (macOS) | Off | Auto-crop to a window; overlapping windows still captured |
| macOS Screen Capture | Method | Display Capture | Modes: Display Capture / Application Capture / Window Capture |
| Screen Capture (XSHM) | Capture Cursor | On | Linux X11 screen capture |
| Screen Capture (PipeWire) | - | - | Requires Wayland |

## Common Failure Modes & Practical Fixes

| Failure mode | Documented anchor | Practical fix |
|---|---|---|
| Camera source displays nothing | "If the device does not support the resolution, the source will not display anything" | Set Resolution/FPS Type to Custom and pick modes the device supports |
| Stutter during playback | Buffering: "turns buffering on which can help if you are getting stuttering during playback" | Set Buffering to Enable |
| Delay from the device | Buffering: "turns buffering off which can help if you are experiencing a delay on the device" | Set Buffering to Disable |
| Window source is blank | "the source will be blank until the original window (or one with the same title) is found" | Fix Window Match Priority; ensure the window title matches |
| Hardware-accelerated window renders black | Capture Method note: "BitBlt is less efficient but may help with certain programs" | Switch Capture Method away from Automatic and compare results (practical convention -- the page does not name browsers) |
| Source breaks after disabling DWM/Aero | "Disabling the Desktop Window Manager (DWM), sometimes called Aero, can interfere with the correct operation of this source on Windows 7 or later" | Re-enable DWM, or use a different source |
| Two Display Capture sources on one display | "You can only add one Display Capture source per display" | Reference the existing Display Capture source in other scenes |
| Cropped display still shows overlapping windows | Crop (macOS): "any windows that overlap the area will still be captured" | Expected behavior; use Window Capture if overlap must be excluded |
| Wrong GPU output captured on a multi-GPU laptop | Multi-Adapter Compatibility exists for the Window 7 BitBlt method | Prefer Window Capture or Game Capture over Display Capture on hybrid-GPU laptops (practical convention -- the multi-GPU laptop scenario is not spelled out on these pages) |
| Camera busy in another application | Not documented on these pages | Close the other application's exclusive hold on the camera, then re-add the source (practical convention) |
| macOS Window Capture feels sluggish | "Window Capture is not as performant as on other platforms. For a smooth capture experience, use Display Capture instead." | Use Display Capture on macOS 10.15 - 12.6; use macOS Screen Capture on 13.0+ |

## Sources

- https://obsproject.com/kb/video-capture-sources (accessed 2026-12-17)
- https://obsproject.com/kb/window-capture-sources (accessed 2026-12-17)
- https://obsproject.com/kb/display-capture-sources (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
