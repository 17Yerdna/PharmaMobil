import java.util.Properties

plugins {
    id("com.google.gms.google-services")
    id("com.google.firebase.crashlytics")
    alias(libs.plugins.androidApplication)
    alias(libs.plugins.composeCompiler)
}

val propsLocales = Properties().apply {
    val archivoLocal = rootProject.file("local.properties")
    if (archivoLocal.exists()) archivoLocal.inputStream().use(::load)
}

val propsFirma = Properties().apply {
    val archivoFirma = rootProject.file("keystore.properties")
    if (archivoFirma.exists()) archivoFirma.inputStream().use(::load)
}
val tieneFirma = listOf("storeFile", "storePassword", "keyAlias", "keyPassword")
    .all { !propsFirma.getProperty(it).isNullOrBlank() }

android {
    namespace = "pe.edu.upeu.pharmamobil"
    compileSdk = libs.versions.android.compileSdk.get().toInt()

    defaultConfig {
        applicationId = "pe.edu.upeu.pharmamobil"
        minSdk = libs.versions.android.minSdk.get().toInt()
        targetSdk = libs.versions.android.targetSdk.get().toInt()
        versionCode = 1
        versionName = "1.0.0"
        val apiBaseUrl = providers.gradleProperty("apiBaseUrl").orNull
            ?: propsLocales.getProperty("api.baseUrl")
            ?: "http://10.0.2.2:8080/api/v1/"
        manifestPlaceholders["apiBaseUrl"] = apiBaseUrl
    }
    signingConfigs {
        if (tieneFirma) {
            create("release") {
                storeFile = file(propsFirma.getProperty("storeFile"))
                storePassword = propsFirma.getProperty("storePassword")
                keyAlias = propsFirma.getProperty("keyAlias")
                keyPassword = propsFirma.getProperty("keyPassword")
            }
        }
    }
    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
    buildTypes {
        release {
            signingConfig = signingConfigs.findByName("release")
            isMinifyEnabled = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    buildFeatures {
        compose = true
    }
}

dependencies {
    implementation(project(":shared"))
    implementation(libs.androidx.activity.compose)
    implementation(libs.compose.uiToolingPreview)
    implementation(libs.koin.android)
    debugImplementation(libs.compose.uiTooling)
}
