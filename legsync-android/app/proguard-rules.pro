# Add project specific ProGuard rules here.
# You can control the set of applied configuration files using the
# proguardFiles setting in build.gradle.kts.

# Keep Room entities
-keep class com.legsync.data.** { *; }

# Keep Kotlin serialization
-keepattributes *Annotation*

# Keep Compose
-keep class androidx.compose.** { *; }
