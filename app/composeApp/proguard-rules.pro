# R8-regler för Snometer (release)

# kotlinx.serialization: behåll appens serialiserare (data.json läses in i Data.kt)
-keepattributes *Annotation*, InnerClasses, Signature
-keep,includedescriptorclasses class app.snometer.**$$serializer { *; }
-keepclassmembers class app.snometer.** {
    *** Companion;
}
-keepclasseswithmembers class app.snometer.** {
    kotlinx.serialization.KSerializer serializer(...);
}

# Ktor refererar till klasser som inte finns på Android
-dontwarn org.slf4j.**
-dontwarn java.lang.management.**
-dontwarn io.ktor.util.debug.**

# Behåll radnummer i kraschrapporter
-keepattributes SourceFile, LineNumberTable
-renamesourcefileattribute SourceFile
