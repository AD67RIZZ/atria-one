plugins {
    id("com.android.application") version "8.13.2"
    id("org.jetbrains.kotlin.android") version "2.3.0"
}
android {
    namespace = "com.atriaone.syncpreview"
    compileSdk = 35
    defaultConfig { applicationId = "com.atriaone.syncpreview"; minSdk = 31; targetSdk = 34; versionCode = 60800; versionName = "6.8.0-review"; ndk { abiFilters += "arm64-v8a" } }
    buildTypes { getByName("debug") { applicationIdSuffix = ".review" }; getByName("release") { applicationIdSuffix = ".review"; isMinifyEnabled = false } }
    sourceSets.getByName("main") { manifest.srcFile("AndroidManifest.xml"); java.srcDirs("src"); res.srcDirs("res"); assets.srcDirs(layout.buildDirectory.dir("generated/atriaAssets")) }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
}
kotlin { jvmToolchain(17) }
dependencies { implementation("com.google.ai.edge.litertlm:litertlm-android:0.18.0") }
val prepareAssets by tasks.registering(Exec::class) {
    workingDir(rootProject.projectDir)
    commandLine("python3", "scripts/prepare_native_assets.py", layout.buildDirectory.dir("generated/atriaAssets").get().asFile.absolutePath)
    outputs.upToDateWhen { false }
}
tasks.named("preBuild") { dependsOn(prepareAssets) }
