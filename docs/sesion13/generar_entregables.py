"""Genera los dos informes de sesión 13 desde evidencias verificadas, sin imágenes sustitutas."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle('Institucion', fontName='Helvetica-Bold', fontSize=19,
    leading=25, alignment=TA_CENTER, textColor=colors.HexColor('#173b55'), spaceAfter=12))
STYLES.add(ParagraphStyle('CentroS13', fontSize=11, leading=16, alignment=TA_CENTER, spaceAfter=10))
STYLES['BodyText'].leading = 15
STYLES['BodyText'].spaceAfter = 9
STYLES['Heading1'].textColor = colors.HexColor('#173b55')

def texto(value, style='BodyText'):
    return Paragraph(escape(str(value)), STYLES[style])

def pie(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#56616b'))
    canvas.drawString(42, 25, 'UPeU | Desarrollo de Aplicaciones Móviles | Sesión 13')
    canvas.drawRightString(letter[0] - 42, 25, str(doc.page))
    canvas.restoreState()

def portada(tipo):
    logo = HERE.parent / 'sesion11' / 'logo_upeu.png'
    return [Spacer(1, 12), Image(str(logo), width=130, height=80, kind='proportional'),
        Spacer(1, 14), texto('Universidad Peruana Unión', 'Institucion'),
        texto('Facultad de Ingeniería y Arquitectura', 'CentroS13'),
        texto('E.P. Ingeniería de Sistemas', 'CentroS13'), Spacer(1, 30),
        texto(f'Informe de {tipo} - Sesión 13', 'CentroS13'),
        texto('Proyecto integrador: sincronización, Firebase y permisos nativos', 'Institucion'),
        Spacer(1, 25), texto('Asignatura: Desarrollo de Aplicaciones Móviles', 'CentroS13'),
        texto('Estudiante: Andrey Fidel Mestanza Bazán', 'CentroS13'),
        texto('Código: 202410351 | Grupo: 1', 'CentroS13'),
        texto('Docente: Mg. Benjamín David Reyna Barreto', 'CentroS13'),
        texto('VI ciclo | Semestre 2026-II', 'CentroS13'),
        texto('Lima, Perú - 4 de noviembre de 2026', 'CentroS13'), PageBreak()]

def pagina(registro):
    bloques = [texto(registro['titulo'], 'Heading1')]
    bloques += [texto(p) for p in registro.get('parrafos', [])]
    figuras = []
    for figura in registro.get('figuras', []):
        path = HERE / figura['archivo']
        if not path.is_file():
            raise FileNotFoundError(f'Falta evidencia auténtica: {path}')
        imagen = Image(str(path))
        imagen._restrictSize(225, 390)
        figuras.append([imagen, texto(figura['pie'], 'BodyText')])
    if figuras:
        # Dos evidencias paralelas por página, cada una con su pie independiente.
        if len(figuras) > 2:
            raise ValueError('Máximo dos figuras por página para conservar legibilidad')
        tabla = Table([[f[0] for f in figuras], [f[1] for f in figuras]],
            colWidths=[(letter[0]-84)/len(figuras)]*len(figuras))
        tabla.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),
            ('ALIGN',(0,0),(-1,0),'CENTER'), ('TOPPADDING',(0,1),(-1,1),10)]))
        bloques.append(tabla)
    if registro.get('tabla'):
        filas = [[texto(c) for c in fila] for fila in registro['tabla']]
        tabla = Table(filas, colWidths=[(letter[0]-84)/len(filas[0])]*len(filas[0]), repeatRows=1)
        tabla.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6edf2')),
            ('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#bcc7ce')),
            ('VALIGN',(0,0),(-1,-1),'TOP'), ('BOTTOMPADDING',(0,0),(-1,-1),8)]))
        bloques.append(tabla)
    bloques.append(PageBreak())
    return bloques

def generar(manifiesto):
    datos = json.loads(Path(manifiesto).read_text(encoding='utf-8'))
    if not datos.get('commit_codigo') or not datos.get('verificado'):
        raise ValueError('Se requieren commit evaluado y verificación real antes de generar informes')
    archivos = {'practica':'S13_GuiaPractica_Mestanza_Bazan.pdf',
        'autonoma':'Mestanza_Andrey_Sesion13_Evidencias.pdf'}
    for tipo, nombre in archivos.items():
        registros = datos[tipo]
        story = portada('guía práctica' if tipo == 'practica' else 'actividad autónoma')
        story += [texto('Índice', 'Heading1')]
        story += [texto(f'{i+3}. {p["titulo"]}') for i,p in enumerate(registros)]
        story.append(PageBreak())
        for registro in registros:
            story += pagina(registro)
        story += [texto('Repositorio y commit evaluado', 'Heading1')]
        base = 'https://github.com/17Yerdna/PharmaMobil'
        for label, url in [('Rama',base+'/tree/codex/feature/integrador-13'),
            ('Commit',base+'/commit/'+datos['commit_codigo'])]:
            story.append(Paragraph(f'{label}: <link href="{escape(url)}" color="blue">{escape(url)}</link>', STYLES['BodyText']))
        story.append(texto('Los enlaces remotos estarán disponibles cuando el autor publique la rama. La verificación local se identifica por el SHA indicado.'))
        salida = HERE / nombre
        SimpleDocTemplate(str(salida), pagesize=letter, leftMargin=42, rightMargin=42,
            topMargin=40, bottomMargin=42, title='Sesión 13 - '+tipo,
            author='Andrey Fidel Mestanza Bazán').build(story, onFirstPage=pie, onLaterPages=pie)
        paginas = len(PdfReader(salida).pages)
        if tipo == 'autonoma' and not 8 <= paginas <= 14:
            raise ValueError(f'Autónoma fuera de extensión: {paginas} páginas')
        if salida.stat().st_size >= 20_000_000:
            raise ValueError('PDF supera 20 MB')
        print(f'{nombre}: {paginas} páginas, {salida.stat().st_size} bytes')

if __name__ == '__main__':
    generar(HERE / 'evidencias.json')
