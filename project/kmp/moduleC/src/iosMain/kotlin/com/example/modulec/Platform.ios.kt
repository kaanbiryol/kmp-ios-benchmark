package com.example.modulec

import platform.UIKit.UIDevice

/**
 * iOS platform-specific implementation for ModuleC
 */
fun getModuleCPlatformName(): String {
    return UIDevice.currentDevice.systemName() + " " + UIDevice.currentDevice.systemVersion
}
