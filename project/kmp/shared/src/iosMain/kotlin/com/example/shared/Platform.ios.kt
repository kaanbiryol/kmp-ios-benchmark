package com.example.shared

import platform.UIKit.UIDevice

/**
 * iOS implementation of getPlatformName.
 */
actual fun getPlatformName(): String {
    return UIDevice.currentDevice.systemName() + " " + UIDevice.currentDevice.systemVersion
}
