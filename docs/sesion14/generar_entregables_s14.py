"""
Generador de Informes Académicos Formales - Sesión 14 (Guía Práctica y Actividad Autónoma)
Desarrollo de Aplicaciones Móviles - Universidad Peruana Unión (UPeU)
Formato institucional Times New Roman heredado de docs/sesion11/generar_informe.py.
"""

from pathlib import Path
from xml.sax.saxutils import escape

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

HERE = Path(__file__).resolve().parent
CAPTURES_DIR = HERE / "capturas"
LOGO_PATH = HERE.parent / "sesion11" / "logo_upeu.png"

FONT_DIR = Path(r"C:\Windows\Fonts")
pdfmetrics.registerFont(TTFont("Times", str(FONT_DIR / "times.ttf")))
pdfmetrics.registerFont(TTFont("Times-Bold", str(FONT_DIR / "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("Times-Italic", str(FONT_DIR / "timesi.ttf")))
pdfmetrics.registerFont(TTFont("Times-BoldItalic", str(FONT_DIR / "timesbi.ttf")))
pdfmetrics.registerFontFamily(
    "Times",
    normal="Times",
    bold="Times-Bold",
    italic="Times-Italic",
    boldItalic="Times-BoldItalic",
)

NAVY = colors.HexColor("#17365A")
BLUE = colors.HexColor("#31577B")
PALE = colors.HexColor("#F2F5F8")
GOLD = colors.HexColor("#C39635")
GRAY = colors.HexColor("#4A5568")
BORDER_GRAY = colors.HexColor("#CBD5E1")
WHITE = colors.white

BODY = ParagraphStyle(
    "body", fontName="Times", fontSize=12, leading=16.5, alignment=TA_JUSTIFY, spaceAfter=8
)
BODY_BULLET = ParagraphStyle(
    "body_bullet",
    parent=BODY,
    leftIndent=16,
    firstLineIndent=-10,
    spaceAfter=5,
)
HEADING = ParagraphStyle(
    "heading",
    fontName="Times-Bold",
    fontSize=16,
    leading=20,
    textColor=NAVY,
    spaceBefore=14,
    spaceAfter=8,
    keepWithNext=True,
)
SUBHEADING = ParagraphStyle(
    "subheading",
    fontName="Times-Bold",
    fontSize=14,
    leading=18,
    textColor=BLUE,
    spaceBefore=10,
    spaceAfter=6,
    keepWithNext=True,
)
CAPTION = ParagraphStyle(
    "caption",
    fontName="Times-Italic",
    fontSize=10,
    leading=13,
    textColor=GRAY,
    alignment=TA_CENTER,
    spaceBefore=4,
    spaceAfter=8,
)
CELL = ParagraphStyle("cell", fontName="Times", fontSize=10.5, leading=13.5, alignment=TA_LEFT)
CELL_BOLD = ParagraphStyle("cell_bold", parent=CELL, fontName="Times-Bold")
CELL_HEAD = ParagraphStyle(
    "cell_head",
    parent=CELL,
    fontName="Times-Bold",
    fontSize=10.5,
    leading=13.5,
    textColor=WHITE,
    alignment=TA_CENTER,
)
CODE_BLOCK = ParagraphStyle(
    "code_block",
    fontName="Courier",
    fontSize=9,
    leading=12.5,
    backColor=colors.HexColor("#F8FAFC"),
    borderColor=BORDER_GRAY,
    borderWidth=0.6,
    borderPadding=7,
    leftIndent=4,
    rightIndent=4,
    spaceBefore=4,
    spaceAfter=8,
)

COVER_UNIV = ParagraphStyle(
    "cover_univ", fontName="Times-Bold", fontSize=17, leading=22, textColor=NAVY, alignment=TA_CENTER
)
COVER_FAC = ParagraphStyle(
    "cover_fac", fontName="Times", fontSize=13, leading=18, alignment=TA_CENTER
)
COVER_KIND = ParagraphStyle(
    "cover_kind", fontName="Times-Bold", fontSize=14.5, leading=19, textColor=BLUE, alignment=TA_CENTER
)
COVER_TITLE = ParagraphStyle(
    "cover_title", fontName="Times-Bold", fontSize=20, leading=26, textColor=NAVY, alignment=TA_CENTER
)
COVER_SUB = ParagraphStyle(
    "cover_sub", fontName="Times-Italic", fontSize=12.5, leading=17, alignment=TA_CENTER
)

SHA256_CERT = "cd6897ca5e2695b5819e1397807cdf28353d79d298299c2a27f83cd4810d2602"
SHA1_CERT = "aa93381f02108a7ac525d76a8191de2d3fe5ded1"
DN_CERT = "CN=Andrey Fidel Mestanza Bazan, OU=Grupo 1, O=UPeU EP Ingenieria de Sistemas, L=Lima, ST=Lima, C=PE"


def p(text, style=BODY):
    return Paragraph(text, style)


def b(text):
    return Paragraph(f"• {text}", BODY_BULLET)


def code(text):
    lines = "<br/>".join(escape(line) for line in text.strip().splitlines())
    return Paragraph(lines, CODE_BLOCK)


def create_table(headers, rows, widths, compact=False):
    data = [[p(h, CELL_HEAD) for h in headers]]
    for row in rows:
        cells = []
        for val in row:
            cells.append(val if isinstance(val, Flowable) else p(str(val), CELL))
        data.append(cells)
    tbl = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    pad = 3.0 if compact else 4.5
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), pad),
                ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
            ]
        )
    )
    return tbl


def make_figure_items(num, filename, desc, target_width=None, max_h=205):
    src = CAPTURES_DIR / filename
    if not src.is_file():
        raise FileNotFoundError(f"Falta captura auténtica: {src}")
    reader = ImageReader(str(src))
    w, h = reader.getSize()
    if target_width is None:
        target_width = 115 if h > w else 450
    disp_w = target_width
    disp_h = disp_w * (h / w)
    if disp_h > max_h:
        disp_h = max_h
        disp_w = disp_h * (w / h)
    img = Image(str(src), width=disp_w, height=disp_h, hAlign="CENTER")
    return [img, Spacer(1, 3), p(f"<b>Figura {num}.</b> {desc}", CAPTION)]


def figure_single(num, filename, desc, target_width=None, max_h=205):
    return KeepTogether(make_figure_items(num, filename, desc, target_width, max_h))


def figure_pair(n1, f1, d1, n2, f2, d2, max_h=175):
    c1 = make_figure_items(n1, f1, d1, 108, max_h=max_h)
    c2 = make_figure_items(n2, f2, d2, 108, max_h=max_h)
    tbl = Table([[c1, c2]], colWidths=[255, 255], hAlign="CENTER")
    tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return KeepTogether([tbl, Spacer(1, 6)])


def make_page_chrome(footer_label):
    def draw(canvas, doc):
        if doc.page == 1:
            return
        canvas.saveState()
        w, h = letter
        canvas.setFont("Times", 8.5)
        canvas.setFillColor(GRAY)
        canvas.drawString(48, h - 34, "PharmaMobil · Desarrollo de Aplicaciones Móviles (Sesión 14)")
        canvas.drawRightString(w - 48, h - 34, "UPeU · Ciclo VI 2026-2")
        canvas.setStrokeColor(BORDER_GRAY)
        canvas.setLineWidth(0.5)
        canvas.line(48, h - 39, w - 48, h - 39)
        canvas.line(48, 42, w - 48, 42)
        canvas.setFont("Times", 9)
        canvas.drawString(48, 28, footer_label)
        canvas.drawRightString(w - 48, 28, f"Página {doc.page}")
        canvas.restoreState()

    return draw


def portada(kind_label, title, subtitle, doc_date):
    story = []
    if LOGO_PATH.is_file():
        reader = ImageReader(str(LOGO_PATH))
        lw, lh = reader.getSize()
        story += [
            Spacer(1, 16),
            Image(str(LOGO_PATH), width=290, height=290 * lh / lw, hAlign="CENTER"),
            Spacer(1, 14),
        ]
    story += [
        p("UNIVERSIDAD PERUANA UNIÓN", COVER_UNIV),
        Spacer(1, 4),
        p(
            "FACULTAD DE INGENIERÍA Y ARQUITECTURA<br/>Escuela Profesional de Ingeniería de Sistemas",
            COVER_FAC,
        ),
        Spacer(1, 26),
        HRFlowable(width="32%", thickness=2.5, color=GOLD, hAlign="CENTER"),
        Spacer(1, 18),
        p(kind_label, COVER_KIND),
        Spacer(1, 8),
        p(title, COVER_TITLE),
        Spacer(1, 10),
        p(subtitle, COVER_SUB),
        Spacer(1, 28),
    ]
    meta = [
        ("Asignatura:", "Desarrollo de Aplicaciones Móviles"),
        ("Estudiante:", "Andrey Fidel Mestanza Bazán (Código: 202410351 · Grupo: 1)"),
        ("Docente:", "Mg. Benjamín David Reyna Barreto"),
        ("Ciclo y Semestre:", "VI Ciclo · Semestre 2026-2"),
        ("Fecha de Elaboración:", doc_date),
        ("Repositorio y Rama:", "https://github.com/17Yerdna/PharmaMobil · feature/builds-14"),
        ("Versión y Etiqueta:", "v1.0.0 (versionCode = 1) · etiqueta v1.0-final"),
    ]
    story += [
        create_table(["Dato Académico", "Información Registrada"], meta, [145, 365]),
        Spacer(1, 22),
        p("Lima, Perú — 2026", COVER_FAC),
        PageBreak(),
    ]
    return story


def construir_practica():
    story = portada(
        "INFORME DE GUÍA PRÁCTICA N.º 14 — SESIÓN 14",
        "Mejoras Finales, Firma Digital y Builds Empaquetados (AAB / APK) con Validación R8 en PharmaMobil",
        "Congelación de alcance, almacén de claves fuera de Git, URL LAN parametrizable,<br/>minificación R8 verificada y recorrido completo sobre compilación release",
        "11 de noviembre de 2026",
    )

    story += [
        p("1. Propósito, Congelación del Alcance y Cierre de Ficha S13", HEADING),
        p(
            "La Sesión 14 corresponde a la transición desde el entorno de desarrollo hacia la entrega formal "
            "prevista para el lunes 16 de noviembre de 2026 (sustentación: martes 17 de noviembre). En cumplimiento "
            "estricto del Paso 1 de la Guía Práctica N.º 14, el equipo congeló el alcance funcional del sistema "
            "PharmaMobil (Kotlin Multiplatform + PharmaSoft Spring Boot): no se añadieron nuevas pantallas, "
            "rediseños visuales ni migraciones del esquema SQLite (<code>PharmaDb</code>). Los ajustes ejecutados se "
            "limitaron exclusivamente al cierre de defectos de empaquetado, configuración segura de firma, reglas "
            "mínimas de reducción de código R8 y parametrización de la URL del servidor para dispositivos físicos."
        ),
        p(
            "Respecto a la rama de trabajo, el repositorio local no contaba con una rama denominada <code>develop</code>; "
            "por ello se cerró la ficha <code>docs/sesion13/INTEGRACION.md</code> sobre la base verificada "
            "<code>codex/feature/integrador-13</code> (commit <code>1469101</code>) y desde ella se creó "
            "<code>feature/builds-14</code>. La tabla siguiente formaliza la clasificación final de los seis huecos "
            "heredados de la Sesión 13."
        ),
        create_table(
            ["N.º", "Momento / Hueco", "Gravedad", "Estado Final (11/11/2026)", "Justificación y Evidencia"],
            [
                ["1", "POST con respuesta perdida o incierta", "Alta", "Cerrado", "PoliticaReintento + bloqueo de reenvío automático y diálogo explícito verificados en release."],
                ["2", "Rechazos sin trazabilidad por fila", "Alta", "Cerrado", "Migración 2.sqm, contador hasta 5 intentos, error persistido y EstadoSincronizacionCard."],
                ["3", "Permiso POST_NOTIFICATIONS y Ajustes", "Media", "Cerrado", "GestorPermisosAndroid resuelve los 3 estados y redirige a Ajustes tras denegación definitiva."],
                ["4", "Cambio de usuario con caché/cola pendiente", "Alta", "Cerrado", "Validación de propietario en cola/sesión verificada en suite de pruebas host y logout limpio."],
                ["5", "Conflictos remotos (DTO sin updatedAt)", "Media", "Limitación declarada", "PharmaSoft congelado no expone versión o marca temporal en DTO; se conserva cambio local para revisión."],
                ["6", "Compilación y archivo Xcode en iOS", "Media", "Limitación declarada", "Estación Windows sin macOS ni Xcode (:shared:iosSimulatorArm64Test deshabilitado por Gradle)."],
            ],
            [28, 128, 56, 86, 212],
            compact=True,
        ),
        Spacer(1, 8),
    ]

    story += [
        p("2. Almacén de Claves, Secreto Fuera de Git y URL Configurable (Pasos 2 y 3)", HEADING),
        p(
            "Antes de generar material criptográfico, se actualizaron las reglas de <code>.gitignore</code> incorporando "
            "<code>keystore.properties</code>, <code>*.jks</code>, <code>*.keystore</code>, <code>*.apk</code>, "
            "<code>*.aab</code>, <code>*.apks</code> y la carpeta local <code>entregas_s14/</code>. Con ello se "
            "garantizó mediante <code>git check-ignore -v keystore.properties</code> que ninguna clave o binario "
            "pueda quedar registrado en el historial de Git."
        ),
        p(
            "Posteriormente se generó el almacén RSA de 2048 bits con vigencia de 10 000 días (caducidad el 29 de marzo "
            "de 2054) en una ruta externa al repositorio (<code>C:\\Users\\andre\\claves\\pharmamobil_equipo1.jks</code>, "
            "con copia de respaldo en subcarpeta separada). Las credenciales reales permanecen únicamente en "
            "<code>keystore.properties</code> y fuera de todo documento o commit."
        ),
        code(
            "# Ejemplo seguro documentado (sin contraseñas reales)\n"
            "storeFile=/ruta/externa/pharmamobil_equipo1.jks\n"
            "storePassword=********\n"
            "keyAlias=equipo1\n"
            "keyPassword=********"
        ),
        p(
            "En <code>androidApp/build.gradle.kts</code> se actualizó el versionado a <code>versionCode = 1</code> y "
            "<code>versionName = \"1.0.0\"</code>, conservando <code>applicationId = \"pe.edu.upeu.pharmamobil\"</code> "
            "para preservar el emparejamiento exacto con <code>androidApp/google-services.json</code> de Firebase. "
            "La configuración de firma <code>release</code> se condicionó a la existencia de <code>keystore.properties</code> "
            "y sus cuatro propiedades. Se probó <code>:androidApp:assembleDebug</code> tanto con el archivo presente "
            "como tras retirarlo temporalmente: en ambos casos el proyecto abrió y compiló con éxito "
            "(<code>VERIFICACION_CLON_LIMPIO=OK</code>)."
        ),
        p("2.1 Solución a la dirección del servicio en teléfonos físicos", SUBHEADING),
        p(
            "La inspección previa detectó que <code>PlatformModule.android.kt</code> fijaba "
            "<code>http://10.0.2.2:8080/api/v1/</code>, dirección válida solo para el emulador Android. Sin modificar "
            "la arquitectura común, se añadió el helper puro <code>normalizarUrlBase()</code> (validado mediante 3 "
            "pruebas unitarias TDD en <code>UrlBaseHelperTest</code>, elevando la suite host a 76 pruebas en verde "
            "sobre 17 suites) y se inyectó <code>pharmamobil.api_url</code> vía <code>AndroidManifest.xml</code> "
            "(<code>manifestPlaceholders[\"apiBaseUrl\"]</code>), permitiendo reorientar la app a la IP LAN del "
            "servidor desde <code>local.properties</code> o <code>-PapiBaseUrl</code>."
        ),
    ]

    story += [
        p("3. Empaquetado AAB/APK, Firma Criptográfica y Minificación R8 (Pasos 4 y 5)", HEADING),
        p(
            "Con <code>isMinifyEnabled = true</code> habilitado en <code>buildTypes.release</code>, se añadieron "
            "reglas mínimas en <code>androidApp/proguard-rules.pro</code> para conservar atributos genéricos y "
            "anotaciones (<code>Signature</code>, <code>InnerClasses</code>, <code>*Annotation*</code>, "
            "<code>SourceFile</code>, <code>LineNumberTable</code>), modelos <code>@Serializable</code> bajo "
            "<code>pe.edu.upeu.pharmamobil.data.remote.dto.**</code>, serializadores <code>$$serializer</code> y "
            "constructores de subtipos <code>ViewModel</code> inyectados por Koin."
        ),
        p(
            "La ejecución conjunta de <code>./gradlew.bat :androidApp:bundleRelease :androidApp:assembleRelease</code> "
            "culminó en estado <code>BUILD SUCCESSFUL</code> (incluyendo <code>minifyReleaseWithR8</code>, "
            "<code>lintVitalRelease</code>, <code>signReleaseBundle</code> y carga de mapa Crashlytics), "
            "produciendo los dos artefactos rotulados conforme a entrega: "
            "<code>Equipo1_ProyectoFinal_Android.aab</code> (7 943 955 bytes) y "
            "<code>Equipo1_ProyectoFinal_Android.apk</code> (3 932 613 bytes)."
        ),
        figure_single(
            1,
            "s14_verificacion_firma.png",
            "Salida auténtica de apksigner verify --print-certs --verbose sobre el APK release y verificación del AAB.",
            target_width=460,
            max_h=225,
        ),
        p(
            "Adicionalmente, <code>jarsigner -verify -verbose -certs</code> sobre el paquete <code>.aab</code> "
            "confirmó la vigencia del certificado hasta el 29 de marzo de 2054. Los datos públicos verificados se "
            "resumen en la huella SHA-256 <code>" + SHA256_CERT + "</code> y SHA-1 <code>" + SHA1_CERT + "</code>."
        ),
        p("4. Situación Real de iOS en el Entorno Actual (Paso 6)", HEADING),
        p(
            "Se auditó la configuración del target Apple en <code>iosApp/Configuration/Config.xcconfig</code>, "
            "alineando <code>MARKETING_VERSION=1.0.0</code> con Android (<code>CURRENT_PROJECT_VERSION=1</code>) y "
            "revisando <code>PRODUCT_BUNDLE_IDENTIFIER=pe.edu.upeu.pharmamobil.PharmaMobil$(TEAM_ID)</code> e "
            "<code>Info.plist</code>. Sin embargo, dado que el entorno de desarrollo opera sobre Windows x86_64, no "
            "se dispone de macOS ni Xcode (Gradle informa explícitamente que <code>iosSimulatorArm64Test</code> queda "
            "deshabilitada porque requiere macOS). Por rigor técnico se declara este límite y no se atribuye "
            "compilación ni exportación <code>.ipa</code> inexistente; su ejecución queda supeditada a un equipo Mac "
            "seleccionando equipo de firma en <i>Signing &amp; Capabilities</i>, destino <i>Any iOS Device</i> y "
            "<code>Product · Archive</code>."
        ),
    ]

    story += [
        p("5. Recorrido Verificado en Compilación Release Minificada (Paso 7)", HEADING),
        p(
            "Para comprobar que la reducción de código R8 no afectó la serialización Ktor, el cifrado "
            "<code>EncryptedSharedPreferences</code> ni la inyección Koin, se desinstaló la compilación debug previa "
            "en <code>Medium_Phone</code> (API 34) y se instaló de forma limpia <code>Equipo1_ProyectoFinal_Android.apk</code>. "
            "Mediante <code>dumpsys package</code> se comprobó ausencia total de la bandera <code>DEBUGGABLE</code> y "
            "versión exacta <code>versionName=1.0.0</code>. Luego se ejecutaron los ocho pasos exigidos monitoreando "
            "<code>adb logcat</code>, sin registrar excepciones fatales ni errores de serialización."
        ),
        figure_pair(
            2,
            "s14_01_release_instalacion.png",
            "Paso 1: Arranque limpio del APK release 1.0.0 recién instalado.",
            3,
            "s14_02_login_release.png",
            "Paso 2: Manejo de credencial inválida (401) diferenciado de falta de red.",
        ),
        figure_pair(
            4,
            "s14_03_crud_validacion_release.png",
            "Paso 3: Validación en formulario; controles debug Test 403 ocultos en release.",
            5,
            "s14_04_rol_403_release.png",
            "Paso 4: Sesión @vendedor (RBAC) restringida en catálogo sin privilegio de escritura.",
        ),
        figure_pair(
            6,
            "s14_05_offline_release.png",
            "Paso 5: Registro offline sin Wi-Fi/datos guardado en SQLite (1 por enviar).",
            7,
            "s14_06_sync_release.png",
            "Paso 6: Reconciliación tras reconexión; ID remoto #009 asignado y 0 pendientes.",
        ),
        figure_pair(
            8,
            "s14_07_permisos_release.png",
            "Paso 7a: Segunda negativa marca denegado definitivamente y muestra Abrir Ajustes.",
            9,
            "s14_07b_firebase_y_aviso.png",
            "Paso 7b: Regreso con permiso concedido y evento de telemetría Firebase solicitado.",
        ),
        figure_single(
            10,
            "s14_08_logout_release.png",
            "Paso 8: Cierre de sesión, force-stop y reapertura en frío verificando borrado de token JWT.",
            target_width=112,
            max_h=175,
        ),
    ]

    story += [
        p("6. Matriz de Dispositivos, Defectos Registrados y Lista de Cotejo", HEADING),
        p(
            "La matriz de pruebas diferencia con transparencia la validación real ejecutada sobre el binario "
            "<code>release</code> minificado en el emulador de clase de las pruebas presenciales pendientes sobre los "
            "dos teléfonos Android físicos del equipo (no conectados por USB a esta estación Windows) y la plataforma iOS."
        ),
        create_table(
            ["Dispositivo / Entorno", "Versión OS", "Artefacto Probado", "Estado Real", "Observaciones"],
            [
                ["Emulador Medium_Phone (AVD)", "Android 14 (API 34)", "Equipo1_ProyectoFinal_Android.apk (release, R8)", "Aprobado (8/8 pasos)", "Logcat limpio; Tink, Koin, DTOs y SQLite operativos."],
                ["Teléfono físico Android 1", "Por registrar", "Equipo1_ProyectoFinal_Android.apk (LAN)", "Pendiente presencial", "Compilar con -PapiBaseUrl=http://<IP_LAN>:8080/api/v1/."],
                ["Teléfono físico Android 2", "Por registrar", "Equipo1_ProyectoFinal_Android.apk (LAN)", "Pendiente presencial", "Marca/SO distinto antes de la entrega final."],
                ["Equipo macOS / iPhone iOS", "iOS / Xcode", "iosApp (MARKETING_VERSION 1.0.0)", "Limitación declarada", "Requiere macOS con Xcode y Apple Developer Team."],
            ],
            [115, 76, 130, 82, 107],
            compact=True,
        ),
        Spacer(1, 10),
        create_table(
            ["ID", "Ámbito", "Descripción resumida (pasos, esperado vs obtenido)", "Sev.", "Estado"],
            [
                ["D-01", "Android LAN", "URL 10.0.2.2 impedía uso en teléfono real -> parametrizada vía Manifest + local.properties.", "Alta", "Corregido"],
                ["D-02", "Build R8", "isMinifyEnabled=false y versionName=1.0 -> activado R8 con reglas DTO/Koin y v1.0.0.", "Alta", "Corregido"],
                ["D-03", "Instalación", "Instalar APK release sobre debug producía INSTALL_FAILED_UPDATE_INCOMPATIBLE.", "Media", "Corregido (doc.)"],
                ["D-04", "Sync conflictos", "DTO sin updatedAt/versión en PharmaSoft impide mezcla automática remota.", "Media", "Limitación decl."],
                ["D-05", "iOS Archive", "Sin entorno macOS/Xcode en estación Windows para firmar y exportar .ipa.", "Media", "Limitación decl."],
            ],
            [36, 74, 265, 45, 90],
            compact=True,
        ),
        Spacer(1, 10),
        p("6.1 Lista de cotejo de la Guía Práctica N.º 14", SUBHEADING),
        create_table(
            ["N.º", "Criterio observable", "Cumple", "Respaldo verificable"],
            [
                ["1", "Ficha de integración S13 cerrada y alcance congelado por escrito", "Sí", "docs/sesion13/INTEGRACION.md (commit 1469101)"],
                ["2", "Almacén de claves existe y cuenta con copia de respaldo externa", "Sí", "pharmamobil_equipo1.jks + carpeta respaldo"],
                ["3", "Ni almacén ni contraseñas en repo; .gitignore lo impide", "Sí", ".gitignore + git check-ignore verificado"],
                ["4", "Proyecto compila para quien no tiene keystore.properties", "Sí", "assembleDebug verificado con y sin archivo"],
                ["5", "Paquete .aab firmado generado sin errores", "Sí", "Equipo1_ProyectoFinal_Android.aab (7.58 MB)"],
                ["6", "Instalable release generado e instalado limpiamente", "Sí (AVD)", "Equipo1_ProyectoFinal_Android.apk en Medium_Phone"],
                ["7", "Verificación muestra titular y huella del certificado", "Sí", "Figura 1 (apksigner verify + SHA-256)"],
                ["8", "Versión release recorrida completa (serialización y DI)", "Sí", "8 pasos verificados con 0 crashes en logcat"],
                ["9", "Minificación activa o decisión documentada", "Sí", "isMinifyEnabled = true con proguard-rules.pro"],
                ["10", "Proyecto iOS con firma/archivo o límite documentado", "Limitación", "Auditoría Config.xcconfig + límite Windows/Xcode"],
                ["11", "Producto probado en al menos dos dispositivos reales en clase", "Pendiente", "Casillas listas; requiere hardware USB presencial"],
                ["12", "Defectos con identificador, pasos, severidad y estado", "Sí", "Tabla D-01..D-05 en docs/sesion14/MATRIZ_PRUEBAS.md"],
                ["13", "versionCode, versionName e identificador declarados coinciden", "Sí", "versionCode=1, versionName=1.0.0, pe.edu.upeu.pharmamobil"],
                ["14", "Commits siguen convención distribuidos en la sesión", "Sí", "Commits atómicos en feature/builds-14"],
            ],
            [26, 232, 68, 184],
            compact=True,
        ),
        Spacer(1, 10),
        p("7. Referencias y Trazabilidad del Repositorio", HEADING),
        b("Google. (2025). <i>Sign your app</i> y <i>Shrink, obfuscate, and optimize your app</i>. Android Developers."),
        b("Google. (2025). <i>About Android App Bundles</i> y <i>Build and test with bundletool</i>. Android Developers."),
        b("Apple. (2025). <i>Distributing your app for beta testing and releases</i>. Apple Developer Documentation."),
        b("Rama evaluada: <code>https://github.com/17Yerdna/PharmaMobil/tree/feature/builds-14</code> · Commit base código/release: <code>b287e67</code> · Pruebas: <code>42b7431</code> · Etiqueta final: <code>v1.0-final</code>."),
    ]
    return story


def construir_autonoma():
    story = portada(
        "ACTIVIDAD AUTÓNOMA — SESIÓN 14 (ENTREGA FINAL)",
        "Guía de Instalación, Checklist de Entrega, Matriz Completa de Pruebas y Ficha de Versión y Firma",
        "Documentación operativa para terceros instaladores, verificación criptográfica,<br/>control previo al 16 de noviembre de 2026 y sustentación del Proyecto Final PharmaMobil",
        "11 de noviembre de 2026",
    )

    story += [
        p("1. Ficha Oficial de Versión y Firma", HEADING),
        p(
            "La presente ficha fija la correspondencia exacta entre el código fuente etiquetado, los binarios "
            "generados y la identidad criptográfica de distribución del equipo. Por política estricta de seguridad, "
            "ni las contraseñas del almacén ni las llaves privadas se transcriben en este informe ni se versionan en Git."
        ),
        create_table(
            ["Campo técnico", "Valor oficial declarado", "Verificación y propósito"],
            [
                ["Nombre de aplicación", "PharmaMobil", "AndroidManifest / strings.xml / Config.xcconfig"],
                ["Identificador (applicationId)", "pe.edu.upeu.pharmamobil", "Mantenido por compatibilidad con Firebase google-services.json"],
                ["versionCode / versionName", "1  /  1.0.0", "Alineado con Config.xcconfig (CURRENT_PROJECT_VERSION=1, MARKETING_VERSION=1.0.0)"],
                ["Etiqueta y Rama Git", "v1.0-final  (rama feature/builds-14)", "Aplica sobre commit verificado posterior al último cambio"],
                ["Paquete tienda (.aab)", "Equipo1_ProyectoFinal_Android.aab", "7 943 955 bytes · firmado con esquema JAR + minificación R8"],
                ["Instalable revisión (.apk)", "Equipo1_ProyectoFinal_Android.apk", "3 932 613 bytes · APK Signature Scheme v2: true"],
                ["Titular certificado (DN)", DN_CERT, "Alias equipo1 · algoritmo RSA 2048 bits (SHA384withRSA)"],
                ["Huella SHA-256", SHA256_CERT, "Confirmada con apksigner verify --print-certs --verbose"],
                ["Huella SHA-1", SHA1_CERT, "Confirmada con keytool -list -v y apksigner"],
                ["Vigencia / Caducidad", "11 nov 2026 — 29 mar 2054 (10 000 días)", "Respaldo del almacén guardado fuera del repo en equipo local"],
                ["Manejo de secretos", "Excluidos mediante .gitignore", "keystore.properties y *.jks jamás subidos a Git ni impresos aquí"],
            ],
            [135, 195, 180],
            compact=True,
        ),
        Spacer(1, 8),
        figure_single(
            1,
            "s14_verificacion_firma.png",
            "Evidencia verificada de apksigner sobre el instalable de entrega y tamaños finales tras compresión R8.",
            target_width=430,
            max_h=175,
        ),
    ]

    story += [
        p("2. Guía de Instalación Paso a Paso (Para Evaluadores o Terceros)", HEADING),
        p(
            "Este instructivo permite a cualquier persona que no participó en el desarrollo levantar el servicio "
            "PharmaSoft, preparar el instalable para un teléfono Android real conectado a la misma red Wi-Fi y "
            "comprobar la autenticidad de la firma antes de recorrer la aplicación."
        ),
        p("2.1 Requisitos previos", SUBHEADING),
        b("Computadora servidor con JDK 21 y Maven (o acceso a instancia activa de <code>PharmaSoft</code> en puerto <code>8080</code>)."),
        b("Teléfono Android con sistema Android 7.0 (API 24) o superior, conectado a la misma red Wi-Fi que el servidor."),
        b("Android SDK Platform Tools (<code>adb</code>) y Build-Tools 34+ si se instalará y verificará por USB."),
        p("2.2 Puesta en marcha del backend PharmaSoft en red local", SUBHEADING),
        b("Ubique la carpeta del servicio backend <code>PharmaSoft</code> e inícielo con perfil <code>dev</code>:"),
        code(
            "cd PharmaSoft\n"
            ".\\mvnw.cmd spring-boot:run -Dspring-boot.run.profiles=dev"
        ),
        b("Verifique en el navegador del servidor que <code>http://localhost:8080/swagger-ui/index.html</code> responda HTTP 200."),
        b("Obtenga la dirección IPv4 local de su máquina (comando <code>ipconfig</code> en Windows, ej. <code>192.168.1.40</code>) y asegure que el firewall permita tráfico entrante TCP al puerto <code>8080</code> en perfil privado."),
        p("2.3 Preparación e instalación del archivo firmado (.apk vs .aab)", SUBHEADING),
        p(
            "<b>Importante:</b> nunca intente instalar el archivo <code>Equipo1_ProyectoFinal_Android.aab</code> en el "
            "teléfono; ese archivo es únicamente el paquete de distribución para Play Store. Utilice siempre el "
            "instalable <code>Equipo1_ProyectoFinal_Android.apk</code>."
        ),
        b("Si el dispositivo es un <b>emulador local</b>, el APK ya apunta por defecto a <code>http://10.0.2.2:8080/api/v1/</code>."),
        b("Si instalará en un <b>teléfono físico</b> conectado al Wi-Fi, recompile el APK de revisión indicando la IP LAN del servidor (sin tocar código fuente, siempre que disponga de su <code>keystore.properties</code> local):"),
        code(".\\gradlew.bat :androidApp:assembleRelease -PapiBaseUrl=http://192.168.1.40:8080/api/v1/"),
        b("Si el teléfono tuvo instalada una versión <i>debug</i> anterior, desinstálela primero para evitar conflicto de firmas (<code>INSTALL_FAILED_UPDATE_INCOMPATIBLE</code>), verifique el certificado e instale:"),
        code(
            "adb uninstall pe.edu.upeu.pharmamobil\n"
            "apksigner verify --print-certs androidApp\\build\\outputs\\apk\\release\\androidApp-release.apk\n"
            "adb install androidApp\\build\\outputs\\apk\\release\\androidApp-release.apk"
        ),
        b("Si transfiere el archivo <code>.apk</code> manualmente al teléfono (sin USB), ábralo desde el gestor de archivos del dispositivo y autorice la instalación desde orígenes conocidos una sola vez."),
    ]

    story += [
        p("2.4 Protocolo de comprobación tras la instalación", SUBHEADING),
        p(
            "Una vez instalada la aplicación con su nombre definitivo (<b>PharmaMobil</b>) e ícono institucional, "
            "desconecte el entorno de desarrollo y recorra los ocho hitos clave usando las cuentas de prueba "
            "configuradas en el perfil de laboratorio de PharmaSoft (solicitar contraseñas de prueba al equipo):"
        ),
        b("<b>Paso 1 — Arranque limpio y login fallido vs válido:</b> ingrese clave errónea y compruebe el aviso de credencial incorrecta (401), distinto del error sin conexión; luego autentique como <code>admin</code>."),
        b("<b>Paso 2 — Catálogo y validación HTTP/formulario:</b> abra <i>Inventario</i>, confirme que el listado carga bajo R8 sin botones de depuración (<code>Test 403</code> oculto), pulse <i>Nuevo</i> y envíe vacío para validar errores por campo; luego cree un producto válido."),
        b("<b>Paso 3 — Restricción por rol (RBAC):</b> inicie sesión con <code>vendedor</code> y confirme que las acciones de escritura quedan ocultas sin expulsar la sesión."),
        b("<b>Paso 4 — Operación offline y reconciliación:</b> active Modo Avión / desactive red, cree un medicamento nuevo verificando la cola pendiente en SQLite; restaure red, confirme reenvío manual sin duplicar y verifique ID definitivo."),
        b("<b>Paso 5 — Permisos nativos y Firebase:</b> pruebe denegar dos veces notificaciones hasta observar <i>Abrir Ajustes</i>, concédalo desde Ajustes del sistema, verifique el aviso local y el disparo de telemetría."),
        b("<b>Paso 6 — Cierre de sesión seguro:</b> pulse <i>Cerrar Sesión</i> en el menú lateral, cierre la app completamente y al reabrir compruebe que exige credenciales nuevamente."),
        figure_pair(
            2,
            "s14_01_release_instalacion.png",
            "Inicio limpio en APK release firmado sin entorno de depuración.",
            3,
            "s14_04_rol_403_release.png",
            "Control RBAC con usuario @vendedor en compilación release minificada.",
        ),
        figure_pair(
            4,
            "s14_05_offline_release.png",
            "Cola persistente offline en SQLite mostrando 1 por enviar.",
            5,
            "s14_06_sync_release.png",
            "Reconciliación remota tras reconectar (ID #009 asignado, 0 pendientes).",
        ),
    ]

    story += [
        p("3. Checklist de Entrega del Proyecto Final (16 de Noviembre de 2026)", HEADING),
        p(
            "Lista de verificación punto por punto previa a la subida oficial del lunes 16 de noviembre (23:59) "
            "y sustentación técnica del martes 17 de noviembre de 2026."
        ),
        create_table(
            ["Bloque", "Ítem de verificación obligatoria", "Estado actual", "Acción / Evidencia vinculada"],
            [
                ["Repositorio", "Alcance congelado y ficha S13 cerrada sin pendientes críticos", "Cumplido", "docs/sesion13/INTEGRACION.md cerrado (1469101)"],
                ["Repositorio", "Rama feature/builds-14 limpia y tag v1.0-final en último commit verificado", "Cumplido", "Etiqueta creada únicamente tras build/PDF finales"],
                ["Repositorio", "Ausencia total de .jks, .keystore, contraseñas o tokens en historial", "Cumplido", "Bloqueado vía .gitignore + verificación git grep"],
                ["Calidad", "Suite común y host ejecutada después del último cambio en código", "Cumplido", "76 pruebas en verde en :shared:testAndroidHostTest"],
                ["Builds", "Paquete .aab firmado generado (:androidApp:bundleRelease)", "Cumplido", "Equipo1_ProyectoFinal_Android.aab (7.58 MB)"],
                ["Builds", "Instalable .apk de revisión firmado con huella verificada (apksigner)", "Cumplido", "Equipo1_ProyectoFinal_Android.apk + SHA-256 verificado"],
                ["Builds", "Minificación R8 activa y probada en runtime sin fallos de DTO/DI/Tink", "Cumplido", "isMinifyEnabled=true + 8 pasos recorridos sin crash"],
                ["Hardware", "Prueba presencial en teléfono Android físico 1 (red LAN)", "Por completar", "Usar -PapiBaseUrl LAN y llenar Matriz Dispositivos"],
                ["Hardware", "Prueba presencial en teléfono Android físico 2 y tercer dispositivo", "Por completar", "Validar por compañero ajeno siguiendo Sección 2"],
                ["Plataforma iOS", "Archivo Xcode / .ipa firmado o limitación documentada con evidencia", "Declarado", "Limitación macOS/Xcode documentada y fechada"],
                ["Documentos", "README, Guía de Instalación, Checklist y Ficha de Firma sin contraseñas", "Cumplido", "README.md y PDFs S14 UPeU completados"],
            ],
            [68, 212, 76, 154],
            compact=True,
        ),
        Spacer(1, 10),
        p("4. Matriz Consolidada de Pruebas (3 Dispositivos) y Seguimiento de Defectos", HEADING),
        p(
            "Para preservar la integridad técnica del entregable, únicamente se marca como aprobado el entorno donde "
            "se ejecutó realmente el paquete <code>release</code> minificado. Los campos de teléfonos físicos quedan "
            "preparados para su llenado inmediato tras la prueba LAN presencial antes del 16 de noviembre."
        ),
        create_table(
            ["#", "Dispositivo / Modelo", "Versión OS", "Conectividad / API", "Resultado 8 pasos", "Defectos asociados"],
            [
                ["1", "Medium_Phone (AVD release)", "Android 14 (API 34)", "10.0.2.2:8080 (emulado)", "Aprobado (8/8)", "D-03 (desinstalar debug previo)"],
                ["2", "Android físico 1 (Equipo)", "Pendiente registro", "IP LAN :8080 (Wi-Fi)", "Pendiente presencial", "Resuelto D-01 (apiBaseUrl)"],
                ["3", "Android físico 2 (Tercero)", "Pendiente registro", "IP LAN :8080 (Wi-Fi)", "Pendiente presencial", "Verificar permisos y ahorro batería"],
                ["4", "Apple iOS / Xcode", "No disponible en Windows", "localhost / LAN", "Limitación declarada", "D-05 (requiere equipo macOS)"],
            ],
            [20, 118, 86, 102, 86, 98],
            compact=True,
        ),
        Spacer(1, 8),
        create_table(
            ["ID", "Severidad", "Causa raíz / Evidencia", "Estado actual"],
            [
                ["D-01", "Alta", "URL fija 10.0.2.2 en PlatformModule.android.kt bloqueaba teléfonos en LAN -> inyectada desde Manifest/Gradle.", "Cerrado (b259445)"],
                ["D-02", "Alta", "R8 desactivado y versión 1.0 en build.gradle.kts -> habilitado con reglas DTO/Ktor/Koin y v1.0.0.", "Cerrado (71d9ce5/b287e67)"],
                ["D-03", "Media", "Choque de firmas debug vs release al actualizar con adb install -> documentado paso de desinstalación limpia.", "Cerrado (Guía Sec. 2.3)"],
                ["D-04", "Media", "DTO backend sin updatedAt/versión impide merge automático remoto; se conserva registro local para revisión.", "Justificado (congelado)"],
                ["D-05", "Media", "Sin acceso a macOS/Xcode en estación Windows; targets Apple auditados sin generación binaria .ipa.", "Declarado como límite"],
            ],
            [36, 56, 314, 104],
            compact=True,
        ),
        figure_pair(
            6,
            "s14_07_permisos_release.png",
            "Resolución de estado DenegadoParaSiempre con ruta directa a Ajustes.",
            7,
            "s14_08_logout_release.png",
            "Reapertura en frío tras logout confirmando limpieza del almacén seguro JWT.",
        ),
        p("5. Trazabilidad y Verificación Final", HEADING),
        b("Repositorio oficial: <code>https://github.com/17Yerdna/PharmaMobil</code> · Rama: <code>feature/builds-14</code> · Etiqueta: <code>v1.0-final</code>."),
        b("Suite unitaria común/host: <b>76/76 pruebas en verde</b> (<code>./gradlew.bat :shared:testAndroidHostTest</code>)."),
        b("Nota de prueba por compañero externo: entregar copia del archivo <code>Equipo1_ProyectoFinal_Android.apk</code> recompilado con la IP LAN correspondiente junto con la Sección 2 de este documento antes del cierre del 16 de noviembre."),
    ]
    return story


def render_pdf(filename, footer_label, story):
    out_path = HERE / filename
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=52,
        bottomMargin=52,
        title=filename.replace(".pdf", ""),
        author="Andrey Fidel Mestanza Bazán",
    )
    chrome = make_page_chrome(footer_label)
    doc.build(story, onFirstPage=chrome, onLaterPages=chrome)
    pages = len(PdfReader(out_path).pages)
    size = out_path.stat().st_size
    if size >= 20_000_000:
        raise ValueError(f"{filename} supera 20 MB: {size}")
    print(f"{filename}: {pages} páginas, {size} bytes")


if __name__ == "__main__":
    render_pdf(
        "S14_GuiaPractica_Mestanza_Bazan.pdf",
        "Andrey Fidel Mestanza Bazán · Guía Práctica N.º 14 (Builds Firmados)",
        construir_practica(),
    )
    render_pdf(
        "S14_ActividadAutonoma_Mestanza_Bazan.pdf",
        "Andrey Fidel Mestanza Bazán · Actividad Autónoma Sesión 14 (Entrega Final)",
        construir_autonoma(),
    )
