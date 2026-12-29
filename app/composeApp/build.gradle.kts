import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    id("org.jetbrains.kotlin.multiplatform")
    id("com.android.application")
    id("org.jetbrains.kotlin.plugin.compose")
    id("org.jetbrains.compose")
    id("org.jetbrains.kotlin.plugin.serialization")
}

kotlin {
    androidTarget {
        compilerOptions { jvmTarget.set(JvmTarget.JVM_17) }
    }
    listOf(iosArm64(), iosSimulatorArm64()).forEach {
        it.binaries.framework {
            baseName = "ComposeApp"
            isStatic = true
        }
    }
    sourceSets {
        commonMain.dependencies {
            implementation(compose.runtime)
            implementation(compose.foundation)
            implementation(compose.material3)
            implementation(compose.ui)
            implementation(compose.components.resources)
            implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.9.0")
            implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.2")
            implementation("io.ktor:ktor-client-core:3.2.3")
        }
        androidMain.dependencies {
            implementation("androidx.activity:activity-compose:1.10.1")
            implementation("io.ktor:ktor-client-okhttp:3.2.3")
            implementation("com.android.billingclient:billing:8.0.0")
            // Billing drar via play-services-basement in fragment 1.1.0, som Play flaggar som inaktuell
            implementation("androidx.fragment:fragment:1.8.9")
        }
        iosMain.dependencies {
            implementation("io.ktor:ktor-client-darwin:3.2.3")
        }
    }
}

compose.resources {
    publicResClass = false
    packageOfResClass = "app.snometer.res"
    generateResClass = always
}

// Signeringsuppgifter kommer från miljövariabler i arbetsflödet (hemligheterna KEYSTORE_*/KEY_*)
val keystoreFile: String? = System.getenv("KEYSTORE_FILE")

android {
    namespace = "app.snometer"
    compileSdk = 36
    defaultConfig {
        applicationId = "app.snometer"
        minSdk = 26
        targetSdk = 36
        versionCode = (System.getenv("VERSION_CODE") ?: "1").toInt()
        versionName = "0.1." + (System.getenv("VERSION_CODE") ?: "0")
        // PAYWALL=off ger ett testbygge utan provperiod och köp (Actions → Android → Run workflow)
        buildConfigField("boolean", "PAYWALL", if (System.getenv("PAYWALL") == "off") "false" else "true")
        buildConfigField("String", "DATA_URL", "\"${project.findProperty("snometerDataUrl")}\"")
    }
    buildFeatures { buildConfig = true }
    signingConfigs {
        if (keystoreFile != null) {
            create("release") {
                storeFile = file(keystoreFile)
                storePassword = System.getenv("KEYSTORE_PASSWORD")
                keyAlias = System.getenv("KEY_ALIAS")
                keyPassword = System.getenv("KEY_PASSWORD")
            }
        }
    }
    buildTypes {
        getByName("release") {
            // R8 krymper och optimerar koden; mappningsfilen följer med i .aab så att Play kan avkoda kraschrapporter
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            if (keystoreFile != null) signingConfig = signingConfigs.getByName("release")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
