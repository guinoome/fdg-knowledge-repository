plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.ksp)
}

// Release signing comes only from the environment (CI secrets), never from the repository.
// Without it, assembleRelease still builds, unsigned, so CI can check the release variant.
val releaseKeystore: String? = System.getenv("MPR_SIGNING_KEYSTORE")?.takeIf { it.isNotBlank() }
val releaseKeyPassword: String? = System.getenv("MPR_SIGNING_PASSWORD")

android {
    namespace = "ph.fdg.feis.mpreviewer"
    compileSdk = 35
    buildToolsVersion = "35.0.0"

    defaultConfig {
        applicationId = "ph.fdg.feis.mpreviewer"
        minSdk = 26
        targetSdk = 35
        versionCode = 3
        versionName = "0.2.0"
        // Where the app looks for newer questions and library content. Public, read-only, HTTPS.
        // Only a test build uses another branch: -PcontentBranch=some/branch
        val contentRoot = "https://raw.githubusercontent.com/guinoome/fdg-knowledge-repository/${providers.gradleProperty("contentBranch").getOrElse("main")}/Projects/Active"
        buildConfigField("String", "CONTENT_BASE_URL", "\"$contentRoot/FEIS-Master-Plumber-Reviewer/content/dist\"")
        buildConfigField("String", "LIBRARY_BASE_URL", "\"$contentRoot/FEIS-HVAC-MEP-Library/content/dist\"")
        // Where the app looks for a newer version of itself (GitHub Releases tagged mpr-v*).
        buildConfigField("String", "APP_RELEASES_API", "\"https://api.github.com/repos/guinoome/fdg-knowledge-repository/releases?per_page=30\"")
        buildConfigField("String", "APP_RELEASES_PAGE", "\"https://github.com/guinoome/fdg-knowledge-repository/releases/\"")
    }

    signingConfigs {
        if (releaseKeystore != null) {
            create("release") {
                storeFile = file(releaseKeystore)
                storeType = "pkcs12"
                storePassword = releaseKeyPassword
                keyAlias = "feis-mpr"
                keyPassword = releaseKeyPassword
            }
        }
    }

    buildTypes {
        release {
            // No R8 shrinking until a device or instrumented test can catch a missing keep
            // rule: the release app runs exactly the code the tests run.
            isMinifyEnabled = false
            isShrinkResources = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.findByName("release")
        }
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    sourceSets {
        // Exported Room schemas, so schema migrations can be tested.
        getByName("test").assets.srcDir("$projectDir/schemas")
    }

    testOptions {
        unitTests {
            isIncludeAndroidResources = true
            all {
                // Robolectric caches its Android runtime jars under user.home. Keep that
                // cache inside the project so paths with unusual characters never appear
                // in jar URLs, and so the cache survives a clean build.
                val home = rootProject.layout.projectDirectory.dir(".robolectric-home").asFile
                it.systemProperty("user.home", home.absolutePath)
                // The library project's formula answers, which this app must reproduce.
                it.systemProperty("library.project", rootDir.resolve("../FEIS-HVAC-MEP-Library").absolutePath)
                it.systemProperty("java.io.tmpdir", home.resolve("tmp").absolutePath)
                it.doFirst { home.resolve("tmp").mkdirs() }
                it.maxHeapSize = "1g"
                it.testLogging {
                    events("passed", "failed", "skipped")
                    exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL
                }
            }
        }
    }

    packaging {
        resources.excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }
}

ksp {
    arg("room.schemaLocation", "$projectDir/schemas")
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.navigation.compose)
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.tooling.preview)
    implementation(libs.compose.material3)
    implementation(libs.compose.material.icons.core)
    implementation(libs.room.runtime)
    implementation(libs.room.ktx)
    ksp(libs.room.compiler)
    implementation(libs.datastore.preferences)
    implementation(libs.kotlinx.serialization.json)
    implementation(libs.kotlinx.coroutines.android)

    debugImplementation(libs.compose.ui.tooling)
    debugImplementation(libs.compose.ui.test.manifest)

    testImplementation(libs.junit)
    testImplementation(libs.robolectric)
    testImplementation(libs.androidx.test.core)
    testImplementation(libs.androidx.test.ext.junit)
    testImplementation(libs.kotlinx.coroutines.test)
    testImplementation(libs.room.testing)
    testImplementation(platform(libs.compose.bom))
    testImplementation(libs.compose.ui.test.junit4)
}
