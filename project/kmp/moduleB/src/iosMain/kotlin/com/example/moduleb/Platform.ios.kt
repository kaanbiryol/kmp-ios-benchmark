package com.example.moduleb

import platform.UIKit.UIDevice

/**
 * iOS platform-specific implementation for ModuleB
 */
fun getModuleBPlatformName(): String {
    return UIDevice.currentDevice.systemName() + " " + UIDevice.currentDevice.systemVersion
}
