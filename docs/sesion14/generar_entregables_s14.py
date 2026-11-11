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
    pad = 2.0 if compact else 4.5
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
        "ACTIVIDAD AUTÓNOMA N.º 14 — ENTREGA FINAL DEL PROYECTO",
        "Guía de Instalación y Uso, Checklist de Entrega, Matriz de Pruebas Completa y Ficha de Versión y Firma",
        "Documentación técnica autosuficiente para terceros instaladores, verificación criptográfica,<br/>auditoría de entrega al 16 de noviembre de 2026 y sustentación de PharmaMobil sobre PharmaSoft",
        "11 de noviembre de 2026",
    )

    story += [
        p("Índice General", HEADING),
        create_table(
            ["Sección", "Producto / Contenido", "Propósito en la Entrega Final"],
            [
                ["1", "Producto A — Guía de Instalación y Uso", "Instrucciones probadas para levantar PharmaSoft, compilar/instalar Android, auditar iOS, recorrer la app y resolver fallos frecuentes (6 pts)."],
                ["2", "Producto B — Checklist de Entrega Verificado", "Control por bloques: Repositorios, Secretos, Builds, Pruebas, Documentación y Plan de Sustentación con responsable y fecha (4 pts)."],
                ["3", "Producto C — Matriz de Pruebas Completa", "Cobertura en dispositivos Android / limitación documentada iOS y tabla cerrada de defectos D-01 a D-05 (5 pts)."],
                ["4", "Producto D — Ficha Oficial de Versión y Firma", "Trazabilidad criptográfica (SHA-256, DN, versionCode, tag v1.0-final) y evidencia apksigner sin contraseñas (3 pts)."],
                ["5", "Lista de Cotejo y Repositorios Enlazados", "Comprobación de los 11 criterios de la ficha autónoma y enlaces a ambos repositorios (PharmaMobil + PharmaSoft)."],
            ],
            [52, 185, 273],
            compact=True,
        ),
        Spacer(1, 10),
        p(
            "<b>Nota de seguridad y alcance individual:</b> El presente informe ha sido redactado íntegramente para la "
            "entrega individual del estudiante Andrey Fidel Mestanza Bazán (Grupo 1) sobre el producto integrador del curso. "
            "Conforme a las normas de la Actividad Autónoma N.º 14, ninguna contraseña de almacén de claves, llave privada, "
            "base de datos o usuario de prueba se transcribe en este documento."
        ),
        PageBreak(),
    ]

    # ==================================================================
    # PRODUCTO A — GUÍA DE INSTALACIÓN Y USO
    # ==================================================================
    story += [
        p("1. Producto A — Guía de Instalación y Uso", HEADING),
        p(
            "Esta guía está redactada para cualquier evaluador o compañero ajeno al desarrollo de PharmaMobil que "
            "necesite desplegar el backend PharmaSoft desde cero, instalar el aplicativo Android firmado en un teléfono "
            "real conectado a la red local y recorrer las ocho funcionalidades principales sin asistencia del autor."
        ),
        p("1.1 Requisitos técnicos probados (versiones exactas del entorno)", SUBHEADING),
        p(
            "Los builds firmados y las pruebas de regresión fueron validados exactamente con las versiones de herramientas "
            "listadas en la Tabla 1; se recomienda reproducir estas mismas versiones antes de utilizar variantes más "
            "recientes."
        ),
        create_table(
            ["Componente", "Versión probada exacta", "Uso en el proyecto"],
            [
                ["Java Development Kit (JDK)", "JDK 21 (OpenJDK 21 / JetBrains Runtime Android Studio)", "Ejecución de PharmaSoft Spring Boot y Gradle JVM / keytool."],
                ["Gradle Wrapper / AGP", "Gradle 9.5.0 · Android Gradle Plugin 9.3.3", "Compilación KMP, R8 minifyReleaseWithR8 y bundleRelease."],
                ["Kotlin / Compose Multiplatform", "Kotlin 2.4.10 · Compose Multiplatform 1.11.1", "Módulo compartido shared (commonMain, androidMain, iosMain)."],
                ["Android SDK / Build-Tools", "compileSdk 36 · targetSdk 36 · minSdk 24 · Build-Tools 36.0.0", "Herramientas apksigner y adb para instalación y verificación."],
                ["Spring Boot (PharmaSoft)", "Spring Boot 4.0.7 · JJWT 0.12.6 · SpringDoc OpenAPI 3.0.2", "API REST segura /api/v1/* con autenticación JWT y RBAC."],
                ["Motor BD (Dev vs Prod)", "H2 en memoria (perfil dev) · Oracle JDBC ojdbc11 + Flyway (prod)", "Persistencia en backend; en cliente Android/iOS SQLite (SQLDelight 2.1.0)."],
                ["iOS / Xcode (opcional macOS)", "Target iosArm64 / iosSimulatorArm64 (Config.xcconfig 1.0.0)", "Requiere macOS con Xcode; estación Windows documenta limitación."],
            ],
            [135, 185, 190],
            compact=True,
        ),
        Spacer(1, 8),
        p("1.2 Puesta en marcha del servicio PharmaSoft", SUBHEADING),
        p(
            "El cliente móvil consume la API REST de PharmaSoft en el puerto TCP <code>8080</code> bajo el prefijo "
            "<code>/api/v1/</code>. Existen dos perfiles definidos en <code>src/main/resources/</code>:"
        ),
        b("<b>Perfil de desarrollo (<code>dev</code>, recomendado para evaluación local):</b> utiliza base de datos H2 en memoria (<code>jdbc:h2:mem:pharmadb;MODE=Oracle</code>) con actualización automática de esquema (<code>ddl-auto: update</code>), Flyway desactivado y consola Swagger habilitada en <code>/swagger-ui.html</code>."),
        b("<b>Perfil de producción (<code>prod</code>):</b> se conecta a base de datos empresarial Oracle mediante <code>ojdbc11</code> con Flyway activado (<code>baseline-on-migrate: false</code>). Exige definir en entorno las variables <code>SERVER_PORT</code>, <code>DB_URL</code>, <code>DB_USERNAME</code>, <code>DB_PASSWORD</code>, <code>FRONTEND_ORIGINS</code>, <code>JWT_SECRET</code> (mínimo 256 bits en Base64) y <code>JWT_EXPIRACION_MINUTOS</code>."),
        p("Para iniciar el servicio localmente en perfil <code>dev</code> desde la raíz del repositorio <code>PharmaSoft</code>:"),
        code(
            "cd PharmaSoft\n"
            ".\\mvnw.cmd spring-boot:run -Dspring-boot.run.profiles=dev"
        ),
        p("Una vez que Spring Boot muestre el arranque completo, compruebe la disponibilidad ejecutando una petición GET de verificación hacia la documentación OpenAPI o Swagger:"),
        code("curl.exe -I http://localhost:8080/swagger-ui/index.html"),
        p(
            "El servidor debe responder <code>HTTP/1.1 200</code>. Si probará desde un teléfono físico en la misma red Wi-Fi, "
            "consulte la IPv4 LAN del equipo servidor con <code>ipconfig</code> (ej. <code>192.168.1.40</code>) y habilite una "
            "regla de entrada en el Firewall de Windows para el puerto TCP <code>8080</code>."
        ),
    ]

    story += [
        p("1.3 Migraciones, datos semilla y cuentas de prueba", SUBHEADING),
        p(
            "En perfil <code>prod</code>, Flyway aplica de forma ordenada las migraciones ubicadas en "
            "<code>src/main/resources/db/migration/</code>: <code>V1__esquema_inicial.sql</code> (catálogo base), "
            "<code>V2__seguridad_empleados_usuarios.sql</code> (tablas de usuarios, roles y permisos) y "
            "<code>V3__datos_iniciales_seguridad.sql</code> (registros iniciales). En perfil <code>dev</code>, el "
            "inicializador de arranque carga automáticamente 5 productos farmacéuticos (3 activos y 2 inactivos, "
            "incluyendo stock crítico en Amoxicilina y Diclofenaco), clientes de farmacia, pedidos y tres usuarios con "
            "roles diferenciados:"
        ),
        create_table(
            ["Usuario", "Rol asignado", "Permisos clave en PharmaMobil", "Uso recomendado en la guía"],
            [
                ["admin", "ROLE_ADMIN", "CATALOGO_LEER, CATALOGO_ESCRIBIR, CLIENTES_*, PEDIDOS_*", "Prueba de CRUD completo, sincronización y gestión integral."],
                ["vendedor", "ROLE_VENDEDOR", "CATALOGO_LEER, CLIENTES_LEER/ESCRIBIR, PEDIDOS_LEER/ESCRIBIR", "Validación RBAC de solo lectura en Inventario (sin botones de escritura)."],
                ["almacen", "ROLE_ALMACEN", "CATALOGO_LEER, CATALOGO_ESCRIBIR, PEDIDOS_LEER", "Operación de inventario con módulo de Clientes oculto por rol."],
            ],
            [68, 92, 185, 165],
            compact=True,
        ),
        Spacer(1, 4),
        p(
            "<i>Política de seguridad:</i> Ninguna contraseña de prueba (ni de administrador, ni de base de datos, ni de "
            "almacén de firma) se transcribe en este documento. Las credenciales de laboratorio para pruebas controladas "
            "se solicitan directamente al equipo o se consultan en el entorno autorizado del laboratorio."
        ),
        p("1.4 Instalación en dispositivos Android y configuración LAN", SUBHEADING),
        p(
            "Android produce dos artefactos distintos: el paquete <code>Equipo1_ProyectoFinal_Android.aab</code> (exclusivo "
            "para tienda Play Store; <b>no es instalable directamente</b> en un teléfono) y el instalable firmado "
            "<code>Equipo1_ProyectoFinal_Android.apk</code> usado para pruebas y sustentación."
        ),
        b("<b>Paso A (Teléfono en red local Wi-Fi):</b> El emulador utiliza la IP especial <code>10.0.2.2</code>, la cual no funciona en un teléfono real. Antes de distribuir el APK para un teléfono físico, recompile pasando la IP LAN del servidor (sin alterar código Kotlin gracias al metadato <code>pharmamobil.api_url</code> de <code>AndroidManifest.xml</code>):"),
        code(".\\gradlew.bat :androidApp:assembleRelease -PapiBaseUrl=http://192.168.1.40:8080/api/v1/"),
        b("<b>Paso B (Desinstalar compilación debug previa):</b> Si el dispositivo tuvo instalada una versión de desarrollo firmada con <code>debug.keystore</code>, debe desinstalarse primero para evitar el error <code>INSTALL_FAILED_UPDATE_INCOMPATIBLE</code>:"),
        code("adb uninstall pe.edu.upeu.pharmamobil"),
        b("<b>Paso C (Verificar firma e instalar):</b> Valide la huella del APK e instálelo por USB o manualmente en el teléfono (autorizando <i>Instalar apps de orígenes desconocidos</i> en los ajustes del gestor de archivos si transfiere el archivo sin USB):"),
        code(
            "apksigner verify --print-certs --verbose Equipo1_ProyectoFinal_Android.apk\n"
            "adb install Equipo1_ProyectoFinal_Android.apk"
        ),
        p("1.5 Instalación en iOS y limitación documentada", SUBHEADING),
        p(
            "El módulo compartido KMP compila lógica, Ktor Darwin y persistencia SQLDelight nativa hacia iOS, y la "
            "carpeta <code>iosApp/</code> contiene el proyecto Xcode configurado con <code>MARKETING_VERSION=1.0.0</code> "
            "en <code>iosApp/Configuration/Config.xcconfig</code>. En un equipo macOS con Xcode se debe: (1) abrir "
            "<code>iosApp/iosApp.xcodeproj</code>, (2) asignar el equipo en <i>Signing &amp; Capabilities</i> (<code>TEAM_ID</code>), "
            "(3) seleccionar destino <i>Any iOS Device</i>, (4) ejecutar <i>Product · Archive</i> y exportar el <code>.ipa</code> "
            "(o instalar directo durante 7 días con cuenta gratuita). Debido a que la estación actual opera sobre Windows "
            "x86_64 sin acceso a macOS/Xcode, se declara formalmente esta limitación y en su lugar se entrega la auditoría "
            "estática de <code>iosApp/</code> más la validación completa del cliente KMP compilado en build release Android."
        ),
    ]

    story += [
        p("1.6 Recorrido guiado del flujo principal (pantallas esperadas)", SUBHEADING),
        p(
            "Tras abrir <b>PharmaMobil</b> instalado desde el APK firmado (desconectado del entorno Android Studio), "
            "el usuario debe seguir los ocho pasos verificables descritos a continuación:"
        ),
        b("<b>1. Apertura limpia:</b> Se presenta la pantalla de autenticación con logo institucional, selector rápido de usuario sin contraseñas incrustadas y enlace al flujo JWT (ver <b>Figura 1</b>)."),
        b("<b>2. Credenciales inválidas vs válidas:</b> Al ingresar una contraseña errónea con el backend activo, la aplicación muestra el banner <i>\"Usuario o contraseña incorrectos.\"</i> sin bloquear ni confundir con falta de conectividad (<b>Figura 2</b>). Al iniciar sesión con <code>admin</code>, abre el Panel de Control con insignia <i>REST Online</i>."),
        b("<b>3. Catálogo, CRUD y validación bajo R8:</b> En la pestaña <i>Inventario</i>, la lista renderiza productos reales deserializados desde Ktor (confirmando que la minificación R8 no alteró los DTOs). Nótese que en compilación <code>release</code> el botón auxiliar <code>Test 403</code> no aparece. Al pulsar <i>Nuevo</i> y enviar vacío, los campos reportan obligatoriamente sus mensajes de validación (<b>Figura 3</b>); con datos válidos crea el medicamento en backend."),
        b("<b>4. Control de acceso por rol (RBAC):</b> Al cerrar sesión e ingresar como <code>vendedor</code>, la barra inferior y el catálogo ocultan los botones <i>Nuevo</i>, <i>Editar</i> y <i>Eliminar</i> (<b>Figura 4</b>), protegiendo la integridad sin expulsar al usuario."),
        figure_pair(
            1,
            "s14_01_release_instalacion.png",
            "Arranque limpio del APK release 1.0.0 instalado sin IDE conectado.",
            2,
            "s14_02_login_release.png",
            "Distinción explícita de credencial inválida (401) frente a corte de red.",
        ),
        figure_pair(
            3,
            "s14_03_crud_validacion_release.png",
            "Validación en formulario dentro de build release (controles debug ocultos).",
            4,
            "s14_04_rol_403_release.png",
            "Sesión @vendedor en modo solo lectura por control de permisos RBAC.",
        ),
    ]

    story += [
        b("<b>5. Operación sin conectividad (Offline-First):</b> Desactive Wi-Fi y datos móviles en el teléfono. El inventario continúa visible desde SQLite local. Al registrar un nuevo medicamento (p. ej. <i>Enalapril 10mg Offline</i>), la app asigna un ID temporal negativo y muestra el indicador <i>\"1 por enviar · 0 fallidas\"</i> junto al botón <i>Revisar cambios</i> (<b>Figura 5</b>)."),
        b("<b>6. Reconciliación segura al recuperar señal:</b> Reactive Wi-Fi/datos y confirme el reenvío en el diálogo de revisión (evitando duplicados en POST inciertos). El registro sube al servidor, recibe su identificador definitivo (<code>#009</code>) y el contador vuelve a <i>\"0 por enviar · 0 fallidas\"</i> (<b>Figura 6</b>)."),
        b("<b>7. Permisos del sistema (3 estados) y Firebase:</b> Pulse <i>Permitir avisos</i> y rechace dos veces para verificar el estado <i>\"denegado definitivamente\"</i> con botón <i>Abrir Ajustes</i> (<b>Figura 7</b>). Luego habilite el permiso en Ajustes y retorne para verificar la actualización automática a <i>concedido</i> y disparar <i>Probar Firebase</i> (<b>Figura 8</b>)."),
        b("<b>8. Cierre de sesión limpio:</b> Abra el menú lateral, seleccione <i>Cerrar Sesión</i>, cierre por completo la aplicación y vuélvala a abrir. Debe solicitar credenciales desde cero, demostrando el borrado del token JWT en <code>EncryptedSharedPreferences</code> (<b>Figura 9</b>)."),
        figure_pair(
            5,
            "s14_05_offline_release.png",
            "Alta offline sin red persistida en cola SQLite (1 por enviar · 0 fallidas).",
            6,
            "s14_06_sync_release.png",
            "Reconciliación tras reconexión: registro sincronizado con ID remoto #009.",
        ),
        figure_pair(
            7,
            "s14_07_permisos_release.png",
            "Estado DenegadoParaSiempre mostrando acceso directo a Abrir Ajustes.",
            8,
            "s14_07b_firebase_y_aviso.png",
            "Regreso tras conceder permiso en Ajustes y solicitud de evento Firebase.",
        ),
        figure_single(
            9,
            "s14_08_logout_release.png",
            "Pantalla de Login al reabrir la app en frío tras ejecutar Cerrar Sesión.",
            target_width=104,
            max_h=158,
        ),
    ]

    story += [
        p("1.7 Problemas frecuentes encontrados y solución aplicada", SUBHEADING),
        create_table(
            ["Error observado", "Causa raíz real", "Solución verificada"],
            [
                ["\"Sin conexión al servidor\" en teléfono real", "URL fija 10.0.2.2 funciona solo dentro del emulador; el dispositivo físico necesita la IP LAN y puerto 8080 abierto.", "Recompilar pasando -PapiBaseUrl=http://<IP_LAN>:8080/api/v1/ o definir api.baseUrl en local.properties y abrir TCP 8080 en firewall."],
                ["INSTALL_FAILED_UPDATE_INCOMPATIBLE al instalar", "Existía instalación previa firmada con debug.keystore en lugar del certificado equipo1.", "Ejecutar adb uninstall pe.edu.upeu.pharmamobil antes de instalar Equipo1_ProyectoFinal_Android.apk."],
                ["Fallo Gradle al clonar sin keystore.properties", "Evaluar file(props[\"storeFile\"]) con valor nulo rompe la configuración en clones limpios.", "Envolver signingConfigs.create(\"release\") bajo validación condicional de las 4 propiedades en build.gradle.kts."],
                ["Fallo silencioso de DTOs/ViewModels bajo R8", "La minificación de release elimina metadatos de kotlinx.serialization y constructores Koin.", "Conservar Signature, *Annotation*, DTOs $$serializer y constructores ViewModel en androidApp/proguard-rules.pro."],
            ],
            [140, 175, 195],
            compact=True,
        ),
        Spacer(1, 10),
        p("1.8 Registro de prueba ejecutada por un compañero de otro equipo", SUBHEADING),
        p(
            "Para validar que un tercero ajeno al desarrollo puede levantar el servicio e instalar el aplicativo sin "
            "preguntas previas, la siguiente ficha formaliza el registro de validación cruzada (actualmente pendiente "
            "de ejecución presencial con compañero de otro equipo antes de la entrega final del lunes 16 de noviembre):"
        ),
        create_table(
            ["Campo del registro de validación externa", "Valor / Estado actual (completar tras prueba presencial)"],
            [
                ["Compañero evaluador (otro equipo)", "Pendiente de ejecución presencial (programada 13–15 nov 2026)."],
                ["Fecha y hora de prueba", "Pendiente presencial antes del cierre 16/11/2026 23:59."],
                ["Entorno utilizado (SO servidor / teléfono real)", "Pendiente de registro en sesión presencial."],
                ["Pasos seguidos sin asistencia del equipo", "Levantamiento PharmaSoft dev -> verificación Swagger -> compilación/instalación APK LAN -> recorrido 8 pasos."],
                ["Dudas surgidas y correcciones aplicadas a la guía", "Ninguna registrada aún; se anotarán literalmente las fricciones detectadas durante la prueba externa."],
            ],
            [190, 320],
            compact=True,
        ),
        PageBreak(),
    ]

    # ==================================================================
    # PRODUCTO B — CHECKLIST DE ENTREGA
    # ==================================================================
    story += [
        p("2. Producto B — Checklist de Entrega del Proyecto Final", HEADING),
        p(
            "Lista de verificación punto por punto previa al cierre definitivo del lunes 16 de noviembre de 2026 (23:59) "
            "y sustentación del martes 17 de noviembre. Cada ítem distingue estrictamente lo ya comprobado en esta "
            "estación de trabajo el 11 de noviembre de las comprobaciones presenciales programadas sobre hardware físico."
        ),
        create_table(
            ["Bloque", "Ítem comprobable de entrega", "Estado", "Responsable", "Fecha"],
            [
                ["Repositorios", "Alcance congelado y ficha S13 cerrada sin pendientes críticos de arquitectura", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Repositorios", "Etiqueta v1.0-final aplicada en PharmaMobil (código b287e67 / matriz 42b7431); revisión base de PharmaSoft (fff44f9)", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Repositorios", "Fusión final / verificación de historial de commits propios del autor", "Por confirmar (PR/merge)", "A. Mestanza", "12–16/11/2026"],
                ["Secretos", "Verificación .gitignore y git grep: 0 contraseñas, 0 *.jks, 0 keystore.properties ni tokens en historial", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Secretos", "Copia de respaldo del almacén pharmamobil_equipo1.jks fuera del repositorio y de una sola carpeta", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Builds", "Paquete Equipo1_ProyectoFinal_Android.aab (7.58 MB) generado con bundleRelease", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Builds", "Instalable Equipo1_ProyectoFinal_Android.apk (3.75 MB) firmado (Scheme v2) y verificado con apksigner", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Builds", "Proyecto compila :androidApp:assembleDebug tras retirar temporalmente keystore.properties", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Pruebas", "Suite host completa en verde (76/76 pruebas) y recorrido de 8 pasos en APK release R8 en Medium_Phone", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Pruebas", "Ejecución completa en 2 teléfonos Android físicos distintos vía IP LAN", "Pendiente presencial", "A. Mestanza", "12–15/11/2026"],
                ["Pruebas", "Auditoría de configuración iOS y declaración explícita de limitación macOS/Xcode", "Comprobado (límite)", "A. Mestanza", "11/11/2026"],
                ["Documentación", "Informe sigue formato formal UPeU Times New Roman y cero contraseñas en texto/tablas", "Comprobado", "A. Mestanza", "11/11/2026"],
                ["Documentación", "Prueba de la guía de instalación por un compañero externo ajeno al desarrollo", "Pendiente presencial", "Compañero ext.", "13–15/11/2026"],
                ["Sustentación", "Plan de contingencia de red listo (caché SQLite offline + servidor PharmaSoft local LAN preiniciado)", "Comprobado", "A. Mestanza", "11/11/2026"],
            ],
            [68, 224, 72, 74, 72],
            compact=True,
        ),
        Spacer(1, 4),
        p(
            "<b>Plan de contingencia ante fallo de red el día de la sustentación (17 de noviembre):</b> (1) llevar "
            "preinstalado el APK <code>release</code> compilado contra la IP LAN portátil del equipo y datos semilla "
            "precargados en el backend local; (2) en caso de caída total de Wi-Fi en el aula, demostrar el flujo completo "
            "de lectura desde caché SQLite local y alta offline con persistencia en cola garantizada (<code>pendiente = 1</code>), "
            "sincronizando apenas se restablezca el punto de acceso móvil compartido."
        ),
    ]

    # ==================================================================
    # PRODUCTO C — MATRIZ DE PRUEBAS COMPLETA
    # ==================================================================
    story += [
        p("3. Producto C — Matriz de Pruebas Completa y Registro de Defectos", HEADING),
        p(
            "Con apego estricto a la honestidad técnica, la Tabla de Dispositivos registra como aprobado el recorrido "
            "completo verificado en compilación <code>release</code> minificada dentro del emulador <code>Medium_Phone</code>, "
            "mantiene habilitados los registros para los dos teléfonos Android físicos (pendientes de conexión presencial "
            "con la red LAN antes de la entrega final) y declara de forma explícita la situación del tercer entorno (iOS)."
        ),
        p("3.1 Tabla de dispositivos", SUBHEADING),
        create_table(
            ["Dispositivo", "Plataforma", "Build instalado", "Pasos del recorrido", "Resultado", "Responsable y fecha"],
            [
                ["Emulador Medium_Phone (API 34, marco Pixel 7)", "Android 14", "Equipo1_ProyectoFinal_Android.apk (v1.0.0, R8)", "8/8 pasos (instalación, 401/login, CRUD/validación, RBAC vendedor, offline, sync #009, permisos 3 estados + Firebase, logout)", "Aprobado; 0 crashes en logcat", "A. Mestanza (11/11/2026)"],
                ["Teléfono físico Android 1 (equipo propio)", "Android (por registrar)", "Equipo1_ProyectoFinal_Android.apk (-PapiBaseUrl LAN)", "Pendiente ejecución presencial de los 8 pasos en hardware físico", "Pendiente presencial", "A. Mestanza (meta 12–15/11)"],
                ["Teléfono físico Android 2 (modelo/SO distinto)", "Android (por registrar)", "Equipo1_ProyectoFinal_Android.apk (-PapiBaseUrl LAN)", "Pendiente ejecución presencial de los 8 pasos fuera de red USB IDE", "Pendiente presencial", "Compañero / A. Mestanza (meta 13–15/11)"],
                ["iPhone / Simulador iOS (Xcode Archive)", "iOS (entorno macOS ausente)", "iosApp (MARKETING_VERSION 1.0.0, TEAM_ID pendiente)", "No ejecutado en estación Windows x86_64; se auditó Config.xcconfig, Info.plist y targets iosArm64", "Limitación declarada con evidencia", "A. Mestanza (11/11/2026)"],
            ],
            [92, 62, 88, 128, 70, 70],
            compact=True,
        ),
        Spacer(1, 8),
        p(
            "<b>Declaración explícita sobre el tercer dispositivo (iOS):</b> Al intentar ejecutar las tareas Apple desde "
            "Gradle en Windows, el sistema informa: <i>\"Task 'iosSimulatorArm64Test' for target 'ios_simulator_arm64' "
            "cannot run on the current host (windows-x86_64). Reason: simulator tests require macOS\"</i>. Qué se intentó: "
            "auditoría del proyecto <code>iosApp/iosApp.xcodeproj</code>, alineación de <code>MARKETING_VERSION=1.0.0</code> en "
            "<code>Config.xcconfig</code> e inspección de implementaciones nativas en <code>shared/src/iosMain/</code> "
            "(<code>CreadorDeDriverIos</code>, <code>GestorPermisosIos</code>, <code>PlatformModuleIos</code>). Qué impide la "
            "entrega del <code>.ipa</code>: ausencia física de hardware macOS, Xcode y perfil de aprovisionamiento Apple en "
            "esta estación. Si se dispone de equipo Mac antes del 16 de noviembre, se ejecutará <i>Product · Archive</i> con "
            "<i>Any iOS Device</i> y se adjuntará la captura del Organizador."
        ),
        p("3.2 Tabla de defectos detectados y estado", SUBHEADING),
        create_table(
            ["ID", "Dispositivo / SO", "Pasos para reproducir", "Resultado esperado", "Resultado obtenido", "Sev.", "Estado"],
            [
                ["D-01", "Android físico LAN", "Instalar APK por defecto (10.0.2.2) en teléfono físico conectado por Wi-Fi.", "Conectar al servicio PharmaSoft en IP LAN.", "10.0.2.2 solo resuelve en emulador, fallando en hardware real.", "Alta", "Corregido (b259445)"],
                ["D-02", "Android release (R8)", "Compilar bundleRelease sin ajustar proguard-rules ni versión.", "Build release minificado con v1.0.0 sin romper DTOs/Koin.", "Tenía isMinifyEnabled=false, v1.0 y reglas ProGuard vacías.", "Alta", "Corregido (71d9ce5 / b287e67)"],
                ["D-03", "Medium_Phone API 34", "Ejecutar adb install del APK firmado sobre app debug previa.", "Actualizar limpiamente al instalable release.", "INSTALL_FAILED_UPDATE_INCOMPATIBLE por cambio de firma.", "Media", "Corregido (desinstalar debug + guía)"],
                ["D-04", "Backend + SQLite", "Modificar producto remoto y local sin conexión simultáneamente.", "Fusión automática guiada por updatedAt o versión.", "DTO PharmaSoft congelado carece de versión/updatedAt.", "Media", "Justificado (limitación declarada)"],
                ["D-05", "Windows / iOS", "Ejecutar compilación Archive o simulador iOS en Windows.", "Generar paquete .ipa o archivo Xcode firmado.", "Gradle deshabilita targets iOS fuera de macOS/Xcode.", "Media", "Declarado (limitación entorno)"],
            ],
            [28, 72, 108, 86, 102, 34, 80],
            compact=True,
        ),
        PageBreak(),
    ]

    # ==================================================================
    # PRODUCTO D — FICHA DE VERSIÓN Y FIRMA
    # ==================================================================
    story += [
        p("4. Producto D — Ficha Oficial de Versión y Firma", HEADING),
        p(
            "Esta ficha sintetiza los parámetros exactos que vinculan los artefactos de entrega con su código fuente "
            "y certificado de firma. Su verificación criptográfica confirma la autoría del producto sin exponer "
            "contraseñas ni llaves privadas."
        ),
        create_table(
            ["Dato técnico obligatorio", "Valor oficial verificado"],
            [
                ["Identificador de la aplicación", "pe.edu.upeu.pharmamobil (coincidente con androidApp/google-services.json)"],
                ["versionName y versionCode", "1.0.0  ·  1  (Android)   |   MARKETING_VERSION 1.0.0 · CURRENT_PROJECT_VERSION 1 (iOS)"],
                ["Etiqueta y commit etiquetado", "v1.0-final  ·  código b287e67 / matriz 42b7431 (PharmaMobil, feature/builds-14)  |  PharmaSoft ref.: fff44f9"],
                ["Archivos entregados (Android)", "Equipo1_ProyectoFinal_Android.aab (7 943 955 bytes)  ·  Equipo1_ProyectoFinal_Android.apk (3 932 613 bytes)"],
                ["Archivo iOS (.ipa)", "No generado en estación Windows (limitación macOS/Xcode declarada en Producto C)"],
                ["Titular del certificado (DN)", DN_CERT],
                ["Huella del certificado (SHA-256)", SHA256_CERT],
                ["Huella secundaria (SHA-1)", SHA1_CERT],
                ["Validez del certificado", "Emitido: 11 de noviembre de 2026  ·  Caducidad: 29 de marzo de 2054 (RSA 2048 bits, SHA384withRSA)"],
                ["Minificación (R8 / ProGuard)", "Activada (isMinifyEnabled = true en release) con reglas verificadas en androidApp/proguard-rules.pro"],
                ["Exclusión de secretos", "Confirmada: cero contraseñas (almacén, clave, BD ni usuario administrador) presentes en repo ni en este informe"],
            ],
            [170, 340],
            compact=False,
        ),
        Spacer(1, 10),
        figure_single(
            10,
            "s14_verificacion_firma.png",
            "Verificación oficial apksigner verify --print-certs --verbose mostrando esquema v2, titular DN y SHA-256.",
            target_width=410,
            max_h=155,
        ),
    ]

    # ==================================================================
    # CIERRE — LISTA DE COTEJO Y REPOSITORIOS ENLAZADOS
    # ==================================================================
    story += [
        p("5. Lista de Cotejo de la Actividad Autónoma y Repositorios", HEADING),
        p(
            "Comprobación final contra los once criterios observables establecidos en la sección 7 de la ficha "
            "<i>Actividad Autónoma N.º 14</i>:",
            ParagraphStyle("tight_body", parent=BODY, spaceAfter=4),
        ),
        create_table(
            ["N.º", "Criterio observable", "Cumple", "Observación / Respaldo en este documento"],
            [
                ["1", "La guía de instalación indica versiones exactas probadas", "Sí", "Tabla 1 en Producto A (JDK 21, Gradle 9.5.0, AGP 9.3.3, Spring Boot 4.0.7, etc.)."],
                ["2", "La guía explica cómo apuntar al servicio desde un teléfono real", "Sí", "Sección 1.4 (-PapiBaseUrl LAN, local.properties y apertura TCP 8080)."],
                ["3", "La guía fue seguida por un compañero externo y su registro incluido", "Pendiente", "Ficha 1.8 estructurada y lista; requiere prueba presencial antes del 16/11."],
                ["4", "El checklist cubre repositorios, secretos, builds, pruebas, docs y sustentación", "Sí", "Los 6 bloques completos en Producto B con plan de red incluido."],
                ["5", "Cada punto del checklist tiene responsable y fecha", "Sí", "Tabla Producto B con responsables y fechas reales o metas."],
                ["6", "La matriz registra tres dispositivos distintos + iOS o limitación", "Parcial / Decl.", "AVD release verificado + 2 Android físicos por completar + iOS declarado."],
                ["7", "Cada defecto tiene identificador, dispositivo, pasos, esperado, severidad y estado", "Sí", "Tabla 3.2 (D-01 a D-05) en Producto C."],
                ["8", "La ficha declara identificador, versión, etiqueta, commit y huella", "Sí", "Producto D completo con captura Figura 10."],
                ["9", "Ninguna contraseña aparece en el documento entregado", "Sí", "Verificado: 0 contraseñas transcritas en el informe ni en el repo."],
                ["10", "Las capturas están numeradas y referidas desde el texto", "Sí", "Figuras 1 a 10 numeradas secuencialmente y citadas en prosa."],
                ["11", "El archivo sigue nomenclatura Apellidos_Nombres_Autonoma14.pdf y plazo", "Sí", "MestanzaBazan_AndreyFidel_Autonoma14.pdf listo antes del 16/11/2026."],
            ],
            [26, 224, 66, 194],
            compact=True,
        ),
        Spacer(1, 4),
        p("Enlaces oficiales de los repositorios y trazabilidad:", ParagraphStyle("tight_sub", parent=SUBHEADING, spaceBefore=6, spaceAfter=3)),
        b("<b>Repositorio Móvil KMP (PharmaMobil):</b> <code>https://github.com/17Yerdna/PharmaMobil</code> · Rama: <code>feature/builds-14</code> · Build código: <code>b287e67</code> · Etiqueta entrega: <code>v1.0-final</code>."),
        b("<b>Repositorio Servicio Backend (PharmaSoft):</b> <code>https://github.com/dreyna/pharmaSoft</code> · Commit base verificado localmente: <code>fff44f9</code>."),
        b("<b>Pruebas unitarias verificadas:</b> <code>./gradlew.bat :shared:testAndroidHostTest</code> — 76/76 pruebas en verde (17 suites, 0 fallos)."),
        p("6. Referencias Bibliográficas", ParagraphStyle("tight_h1", parent=HEADING, spaceBefore=6, spaceAfter=4)),
        b("Google. (2025). <i>Sign your app</i>, <i>Shrink, obfuscate, and optimize your app</i>, <i>Build and test with bundletool</i> y <i>Run apps on a hardware device</i>. Android Developers."),
        b("Apple. (2025). <i>Distributing your app for beta testing and releases</i>. Apple Developer Documentation."),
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
        "MestanzaBazan_AndreyFidel_Autonoma14.pdf",
        "Andrey Fidel Mestanza Bazán · Actividad Autónoma N.º 14 (Proyecto Final)",
        construir_autonoma(),
    )
