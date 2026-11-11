# Reglas R8 / ProGuard mínimas para PharmaMobil (Sesión 14)

# Conservar metadatos de firma genérica, anotaciones y líneas para Crashlytics / deserialización
-keepattributes Signature,InnerClasses,EnclosingMethod,*Annotation*,SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile

# Conservar modelos DTO, serializadores generados por kotlinx.serialization y tipos genéricos (PaginaResponseDto<T>)
-keep,includedescriptorclasses class pe.edu.upeu.pharmamobil.data.remote.dto.** { *; }
-keep @kotlinx.serialization.Serializable class pe.edu.upeu.pharmamobil.data.remote.dto.** { *; }
-keep,includedescriptorclasses class pe.edu.upeu.pharmamobil.data.remote.dto.**$* { *; }
-keepclassmembers class * {
    @kotlinx.serialization.Serializable <fields>;
}
-keep class kotlinx.serialization.KSerializer

# Conservar constructores de ViewModels instanciados vía Koin
-keep class * extends androidx.lifecycle.ViewModel {
    <init>(...);
}
