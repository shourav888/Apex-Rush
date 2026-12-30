# Apex Rush — Native Rebuild

This branch starts a clean Android-native migration. It does not wrap HTML, JavaScript, Three.js, or a WebView.

## Implemented foundation
- Kotlin Android application module
- OpenGL ES 2.0 rendering surface
- Procedural circuit ribbon and terrain base geometry
- Landscape immersive activity and continuous render loop
- Minimum Android API 23

## Production game systems still required
1. Vehicle mesh, materials, suspension, wheels and cockpit
2. Circuit spline authoring, kerbs, barriers, pit lane, grandstands and trackside assets
3. Vehicle dynamics: tyre load, grip, slip, aero, braking, drivetrain and collisions
4. AI drivers, race session, rules, flags, pit strategy and safety car
5. Garage, event selection, race setup, camera modes and compact in-race HUD
6. Performance tiers, thermal stability and real-device profiling

## Build
Open this branch as an Android Gradle project in Android Studio with JDK 17 and Android SDK 35. The project currently has no Gradle wrapper committed, so use Android Studio's Gradle integration or add a wrapper from a trusted local Gradle installation.

## Status
This is an early native renderer foundation, not a finished Monoposto-equivalent game and not a release APK. No device test or APK build is claimed. Monoposto is a high-level reference for interaction and presentation only; Apex Rush uses original code, models, textures, sounds and branding.
