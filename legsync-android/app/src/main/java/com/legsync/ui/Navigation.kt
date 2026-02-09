package com.legsync.ui

/**
 * Navigation destinations for the app.
 */
sealed class Screen(val route: String) {
    object Onboarding : Screen("onboarding")
    object Calibration : Screen("calibration")
    object Session : Screen("session")
    object Summary : Screen("summary")
    object History : Screen("history")
    object Settings : Screen("settings")
}
