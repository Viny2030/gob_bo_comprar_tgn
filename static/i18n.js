// Idioma de la interfaz (ES/EN). El HTML se escribe en español y acá se traduce lo que
// se muestra: textos fijos (T) y textos armados con datos (R). Nombres de organismos,
// programas, proveedores y demás datos no están en el diccionario y quedan como vienen.
// Un texto nuevo en español queda sin traducir hasta agregarlo al diccionario.
(() => {
  const CFG = {"donde": "header nav", "enlaces": ["/red", "/manual"]};
  const T = {
   "La fuente no publicó datos nuevos": "The source has not published new data",
   "Reporte diario de licitaciones y contratos": "Daily report of tenders and contracts",
   "Reporte diario de contrataciones": "Daily procurement report",
   "Adjudicaciones COMPR.AR 2016-2026": "COMPR.AR awards 2016-2026",
   "Boletín Oficial · COMPR.AR · TGN": "Official Gazette · COMPR.AR · TGN",
   "días hábiles": "business days",
   "cruce manual (la fuente publica por períodos)": "manual cross-check (the source publishes by period)",
   "Contratos de JGM, SGP y Presidencia": "Contracts of the Chief of Cabinet Office, General Secretariat and Presidency",
   "Nómina de autoridades": "List of officials",
   "Mapa del Estado (carga manual)": "State organisation map (manual load)",
   "manual, mensual": "manual, monthly",
   "Coincidencias entre nómina y proveedores": "Matches between officials and suppliers",
   "Cálculo propio (contratos y nómina)": "Own calculation (contracts and officials)",
   "Presupuesto de la JGM 2026": "Chief of Cabinet Office budget 2026",
   "Informes de auditoría interna de la SIGEN": "SIGEN internal audit reports",
   "SIGEN (Archivo Web)": "SIGEN (web archive)",
   "semanal (puede requerir carga manual)": "weekly (may require manual load)",
   "Índice de riesgo (IRI) por organismo": "Risk index (IRI) by agency",
   "Justicia · Legislativo · Senadores · COMPR.AR": "Judiciary · Chamber of Deputies · Senate · COMPR.AR",
   "Riesgo de contratación y grafo de proveedores": "Procurement risk and supplier graph",
   "Casos y resoluciones": "Cases and resolutions",
   "OCDE (2026) · resoluciones de cada autoridad": "OECD (2026) · resolutions from each authority",
   "carga manual": "manual load",
   "Presencia en Argentina (filiales y CUIT)": "Presence in Argentina (subsidiaries and CUIT)",
   "Relevamiento propio sobre fuentes públicas": "Own survey of public sources",
   "sin fecha de corte": "no cut-off date",
   "No tiene un plazo de actualización definido.": "It has no defined update deadline.",
   "Novedades del DOJ y la SFO": "DOJ and SFO news",
   "ninguna sin revisar": "none pending review",
   "Presupuesto y cifras verificadas": "Budget and verified figures",
   "Inflación usada para deflactar": "Inflation used for deflating",
   "INDEC vía BCRA": "INDEC via BCRA",
   "Índices macroeconómicos": "Macroeconomic indices",
   "Decisiones Administrativas": "Administrative Decisions",
   "Boletín Oficial": "Official Gazette",
   "Solo se publican cuando hay una nueva: no tienen plazo.": "They are only published when there is a new one: no deadline.",
   "Indicadores sociales": "Social indicators",
   "DEIS (Salud) · SNIC (Seguridad)": "DEIS (Health) · SNIC (Security)",
   "Anuario 2024 (DEIS) / Informe 2024 (SNIC)": "2024 Yearbook (DEIS) / 2024 Report (SNIC)",
   "quincenal": "fortnightly",
   "Declaraciones juradas": "Asset declarations",
   "Oficina Anticorrupción (datos.jus.gob.ar)": "Anti-Corruption Office (datos.jus.gob.ar)",
   "la fuente publica por ejercicio": "the source publishes by fiscal year",
   "Constancias de inscripción": "Tax registration records",
   "Magistrados, vacantes y renuncias": "Judges, vacancies and resignations",
   "Otros datasets de Justicia": "Other justice datasets",
   "Corte Suprema: composición, anuarios y presupuesto": "Supreme Court: composition, yearbooks and budget",
   "CSJN (carga manual)": "CSJN (manual load)",
   "manual, con aviso semanal de cambios": "manual, with a weekly change alert",
   "Nómina, bloques y distritos": "Members, caucuses and districts",
   "composición vigente": "current composition",
   "Asistencia por diputado (NAPE)": "Attendance by deputy (NAPE)",
   "HCDN — estadísticas de asistencia (PDF)": "HCDN — attendance statistics (PDF)",
   "diaria (la HCDN publica por período)": "daily (HCDN publishes by period)",
   "Proyectos presentados (PDA)": "Bills introduced (PDA)",
   "HCDN — portal de datos (CKAN)": "HCDN — data portal (CKAN)",
   "sin actualizar hoy (se conservan los valores anteriores)": "not updated today (previous values are kept)",
   "Presupuesto HCDN (crédito y devengado)": "HCDN budget (appropriation and accrued)",
   "Presupuesto Abierto — SAF 313": "Open Budget — SAF 313",
   "Presupuesto Abierto — SAF 312": "Open Budget — SAF 312",
   "Presupuesto Abierto": "Open Budget",
   "Presupuesto Abierto (MECON)": "Open Budget (MECON)",
   "diaria (la fuente publica cortes periódicos)": "daily (the source publishes periodic cut-offs)",
   "Autonomía presupuestaria (IAP)": "Budget autonomy (IAP)",
   "Indicadores anuales de referencia (CRC, RPS, COLS, RLS, IAD, TVD)": "Annual reference indicators (CRC, RPS, COLS, RLS, IAD, TVD)",
   "HCDN Transparencia · Directorio Legislativo · Reglamento HCDN": "HCDN Transparency · Directorio Legislativo · HCDN Rules of Procedure",
   "anual (carga manual)": "annual (manual load)",
   "Valores fijos en el HTML: se actualizan a mano cuando se publica el balance anual.": "Fixed values in the page: updated by hand when the annual report is published.",
   "Nómina, bloques y provincias": "Members, caucuses and provinces",
   "Reportes por partido y provincia": "Reports by party and province",
   "Comisiones": "Committees",
   "integración vigente": "current membership",
   "Versiones taquigráficas de las sesiones": "Session transcripts",
   "diaria (hay sesiones de marzo a noviembre)": "daily (sessions run from March to November)",
   "Dieta de los senadores (recibo oficial)": "Senators' allowance (official pay slip)",
   "senado.gob.ar (recibo oficial PDF)": "senado.gob.ar (official pay slip PDF)",
   "diaria (el Senado publica un recibo por mes)": "daily (the Senate publishes one slip per month)",
   "El monitor revisa el recibo todos los días; si el período no avanza, el Senado no publicó uno nuevo.": "The monitor checks the slip every day; if the period does not advance, the Senate has not published a new one.",
   "Presupuesto del Senado (crédito vigente)": "Senate budget (current appropriation)",
   "manual (valor escrito en las páginas)": "manual (value written in the pages)",
   "Valor fijo en el HTML: se actualiza a mano con el último corte de Presupuesto Abierto.": "Fixed value in the page: updated by hand with the latest Open Budget cut-off.",
   "semanal": "weekly",
   "mensual": "monthly",
   "El aviso no indica un procedimiento de selección reconocible.": "The notice does not state a recognisable selection procedure.",
   "Poder Judicial o Ministerio Público (régimen propio): no se evalúa contra el Dec. 1030/2016.": "Judiciary or Public Prosecutor's Office (own regime): not assessed against Decree 1030/2016.",
   "Universidad nacional (régimen propio; verificar uso de COMPR.AR): no se evalúa contra el Dec. 1030/2016.": "National university (own regime; check COMPR.AR use): not assessed against Decree 1030/2016.",
   "Contratación directa: verificar la causal invocada (art. 25, inc. d, Dec. 1023/2001).": "Direct procurement: check the ground invoked (art. 25, para. d, Decree 1023/2001).",
   "Obra pública (Ley 13.064)": "Public works (Law 13.064)",
   "Decreto Delegado 1023/2001 · Decreto 1030/2016 · Disposición ONC 62/2024 · Disposición ONC 65/2016": "Delegated Decree 1023/2001 · Decree 1030/2016 · ONC Provision 62/2024 · ONC Provision 65/2016",
   "Cargando…": "Loading…",
   "Cargando...": "Loading...",
   "Cargando datos...": "Loading data...",
   "Cargando datos…": "Loading data…",
   "Sin datos": "No data",
   "Sin datos.": "No data.",
   "Detalle": "Detail",
   "Estado": "Status",
   "Organismo": "Agency",
   "Organismos": "Agencies",
   "Proveedor": "Supplier",
   "Proveedores": "Suppliers",
   "Fuente": "Source",
   "Monto": "Amount",
   "Todos": "All",
   "Tipo": "Type",
   "Riesgo": "Risk",
   "Nombre": "Name",
   "Apellido": "Last name",
   "Archivo": "File",
   "Cómo funciona este sitio": "How this site works",
   "Relación con los otros sitios del ecosistema": "How this site connects to the rest of the ecosystem",
   "Argentina · Pesos (ARS)": "Argentina · Pesos (ARS)",
   "Caja de Ahorro": "Savings account",
   "Titular": "Holder",
   "Argentina · Dólares (USD)": "Argentina · US dollars (USD)",
   "Caja de Ahorro Dólares": "US dollar savings account",
   "Caja Ahorro Dólares": "US dollar savings account",
   "Caja de Ahorro en Dólares": "US dollar savings account",
   "Caja de Ahorro · Pesos": "Savings account · Pesos",
   "Caja de Ahorro · Dólares": "Savings account · US dollars",
   "Desde el Exterior (USD Wire)": "From abroad (USD wire)",
   "Banco": "Bank",
   "Beneficiario": "Beneficiary",
   "Dirección": "Address",
   "Cuenta USD": "USD account",
   "Número de cuenta": "Account number",
   "Número": "Number",
   "Investigador en economía política y fenómenos de corrupción. Doctor en Ciencias Económicas. Autor de la teoría de": "Researcher in political economy and corruption phenomena. PhD in Economics. Author of the theory of",
   "Investigador en economía política y fenómenos de corrupción. Autor de la teoría de": "Researcher in political economy and corruption phenomena. Author of the theory of",
   "Transferencia Regresiva de Ingresos": "Regressive Income Transfer",
   "y desarrollador del algoritmo aplicado al análisis de contrataciones públicas.": "and developer of the algorithm applied to the analysis of public procurement.",
   "Publicaciones en": "Published in",
   "(Emerald Publishing). Asesor en transparencia y auditoría algorítmica del gasto público.": "(Emerald Publishing). Adviser on transparency and algorithmic auditing of public spending.",
   "(Emerald Publishing) · Asesor en transparencia y auditoría algorítmica del gasto público.": "(Emerald Publishing) · Adviser on transparency and algorithmic auditing of public spending.",
   "📅 De dónde salen estos datos y cuándo se actualizaron": "📅 Where this data comes from and when it was updated",
   "todo al día": "all up to date",
   "Al día": "Up to date",
   "Atrasado": "Behind",
   "Dato": "Data",
   "Período que cubre": "Period covered",
   "Última carga": "Last load",
   "diaria": "daily",
   "manual": "manual",
   "Que el sitio se haya actualizado hoy no significa que el dato sea de hoy: la columna “Período que cubre” dice a qué fecha corresponde.": "A site updated today does not mean the data is from today: the “Period covered” column shows the date it refers to.",
   "📊 Dashboard": "📊 Dashboard",
   "📖 Manual": "📖 Manual",
   "📘 Manual": "📘 Manual",
   "Privatización / Concesión": "Privatisation / Concession",
   "Obra Pública / Contratos": "Public works / Contracts",
   "Tarifas Servicios Públicos": "Public utility rates",
   "Precios de Consumo Regulados": "Regulated consumer prices",
   "Salarios y Paritarias": "Wages and collective bargaining",
   "Jubilaciones / Pensiones": "Retirement / Pensions",
   "Traslado de Impuestos": "Tax pass-through",
   "Estado a Privados": "State to private parties",
   "Estado a Empresas": "State to companies",
   "Usuarios a Concesionarias": "Users to concession holders",
   "Consumidores a Productores": "Consumers to producers",
   "Asalariados a Empleadores": "Employees to employers",
   "Jubilados al Estado": "Retirees to the State",
   "Contribuyentes al Estado": "Taxpayers to the State",
   "🚨 Flujo Completo": "🚨 Full flow",
   "⚠️ Riesgo Licitatorio": "⚠️ Tender risk",
   "Riesgo Licitatorio": "Tender risk",
   "ℹ️ Origen": "ℹ️ Origin",
   "Origen": "Origin",
   "Organismo con pagos": "Agency with payments",
   "⚖️ Monitor de Contratos y Licitaciones Públicas": "⚖️ Public Contracts and Tenders Monitor",
   "Monitor de Contratos y Licitaciones Públicas - Ph.D. Monteverde": "Public Contracts and Tenders Monitor - Ph.D. Monteverde",
   "Ph.D. Vicente Humberto Monteverde · Algoritmos contra la Corrupción": "Ph.D. Vicente Humberto Monteverde · Algorithms against Corruption",
   "🗺️ Mapa": "🗺️ Map",
   "🏛️ Licitaciones": "🏛️ Tenders",
   "📥 Carga de Datos": "📥 Data loading",
   "📖 Documentación": "📖 Documentation",
   "🩺 Estado": "🩺 Status",
   "💛 Apoyar este proyecto": "💛 Support this project",
   "Las administraciones públicas están obligadas a la transparencia.": "Public administrations are bound by transparency.",
   "Tenemos derecho a la información pública.": "We have a right to public information.",
   "Tenés derecho a saber qué se hace con tu dinero.": "You have a right to know what is done with your money.",
   "Completá tus datos y te enviamos la información para realizar tu donación.": "Fill in your details and we will send you the information to donate.",
   "Email": "Email",
   "¿Desde dónde donás?": "Where are you donating from?",
   "— Seleccioná —": "— Select —",
   "🇦🇷 Desde Argentina": "🇦🇷 From Argentina",
   "Ver datos para transferir →": "See transfer details →",
   "🇦🇷 Datos para transferencia desde Argentina": "🇦🇷 Transfer details from Argentina",
   "💵 En Pesos": "💵 In pesos",
   "💵 En Dólares": "💵 In US dollars",
   "¡Muchas gracias por apoyar la transparencia! 🙏": "Thank you for supporting transparency! 🙏",
   "Tu nombre": "Your first name",
   "Tu apellido": "Your last name",
   "tu@email.com": "you@email.com",
   "Por favor completá todos los campos.": "Please fill in all fields.",
   "Procesos Analizados": "Processes analysed",
   "Intensidad Promedio": "Average intensity",
   "Alertas Alto Riesgo": "High-risk alerts",
   "Total Reportes": "Total reports",
   "📁 Último reporte:": "📁 Latest report:",
   "Distribución por Tipo de Fenómeno": "Distribution by type of phenomenon",
   "Nivel de Riesgo": "Risk level",
   "Detalle del Análisis Algorítmico": "Algorithmic analysis detail",
   "Nro Proceso": "Process no.",
   "Tipo Decisión": "Decision type",
   "Índice": "Index",
   "Aviso:": "Notice:",
   "Esta herramienta es de carácter experimental y académico. Los datos provienen de fuentes públicas oficiales del Estado argentino. Los resultados son indicadores algorítmicos de riesgo — no implican juicio de valor, acusación ni determinación de responsabilidad sobre ninguna empresa, organismo o persona. El objetivo es promover la transparencia y el debate informado sobre el gasto público.": "This tool is experimental and academic. The data come from official public sources of the Argentine State. The results are algorithmic risk indicators — they imply no value judgement, accusation or finding of liability about any company, agency or person. The aim is to promote transparency and informed debate on public spending.",
   "Esta herramienta es de carácter experimental y académico. Los datos provienen de fuentes públicas oficiales del Estado argentino. Los resultados son indicadores algorítmicos de riesgo — no implican juicio de valor, acusación ni determinación de responsabilidad sobre ninguna empresa, organismo o persona.": "This tool is experimental and academic. The data come from official public sources of the Argentine State. The results are algorithmic risk indicators — they imply no value judgement, accusation or finding of liability about any company, agency or person.",
   "Cantidad": "Count",
   "Bajo": "Low",
   "Medio": "Medium",
   "Alto": "High",
   "📭 Sin datos disponibles": "📭 No data available",
   "No hay reportes cargados todavía. Para ver datos en el dashboard:": "No reports loaded yet. To see data on the dashboard:",
   "\"Iniciar Ciclo de Análisis Completo\"": "\"Start the full analysis cycle\"",
   "📥 Ir a Carga de Datos": "📥 Go to Data loading",
   "No hay reportes disponibles. Ejecute un análisis en vivo.": "No reports available. Run a live analysis.",
   "Carga de Datos - Monitor XAI": "Data loading - XAI Monitor",
   "📥 Carga del dataset": "📥 Dataset loading",
   "Desde el 22/10/2026 el Boletín Oficial no responde a servidores ubicados fuera de Argentina, así que el análisis ya no se ejecuta en este servidor. Los reportes diarios (BORA → Comprar → TGN, con la matriz XAI aplicada) se generan en un equipo en Argentina y se publican en el repositorio del proyecto. Desde acá se cargan esos reportes y se elige qué día ver.": "Since 22 Oct 2026 the Official Gazette does not respond to servers outside Argentina, so the analysis no longer runs on this server. Daily reports (BORA → Comprar → TGN, with the XAI matrix applied) are generated on a computer in Argentina and published in the project repository. Here you load those reports and choose which day to view.",
   "🔄 Traer reportes publicados": "🔄 Fetch published reports",
   "📅 Días con reporte": "📅 Days with a report",
   "📁 Día": "📁 Day",
   "Día": "Day",
   "🏛️ ver licitaciones y marco normativo →": "🏛️ see tenders and legal framework →",
   "⬇️ descargar Excel": "⬇️ download Excel",
   "📤 Carga manual de un reporte (administración)": "📤 Manual report upload (administration)",
   "Para cargar un Excel generado fuera del circuito automático (por ejemplo, con": "To upload an Excel file generated outside the automatic pipeline (for example, with",
   "sin publicar). Si el día ya tiene reporte, el anterior se respalda antes de reemplazarlo.": "without publishing). If the day already has a report, the previous one is backed up before being replaced.",
   "Clave de administración": "Administration key",
   "📤 Cargar reporte": "📤 Upload report",
   "Cargando días disponibles...": "Loading available days...",
   "Todavía no hay reportes cargados": "No reports loaded yet",
   "Error cargando días": "Error loading days",
   "⏳ Consultando el repositorio...": "⏳ Checking the repository...",
   "El servidor ya tenía todos los reportes publicados": "The server already had all published reports",
   "Elegí el día y el archivo.": "Choose the day and the file.",
   "🏛️ Ver ese día en Licitaciones →": "🏛️ See that day in Tenders →",
   "Monitor de Licitaciones · Ph.D. Monteverde": "Tenders Monitor · Ph.D. Monteverde",
   "Datos al:": "Data as of:",
   "· Fuentes: BORA Sección 3ra · Comprar.gob.ar · TGN": "· Sources: BORA Third Section · Comprar.gob.ar · TGN",
   "🚀 Actualizar datos en vivo": "🚀 Update data now",
   "📭 Sin datos cargados.": "📭 No data loaded.",
   "Presioná": "Press",
   "Actualizar datos en vivo": "Update data now",
   "para traer los reportes publicados del ciclo BORA → Comprar → TGN.": "to fetch the published reports of the BORA → Comprar → TGN cycle.",
   "📡 Flujo de monitoreo · BORA → Comprar → TGN": "📡 Monitoring flow · BORA → Comprar → TGN",
   "BORA · Sección 3ra": "BORA · Third Section",
   "BORA Sección 3ra": "BORA Third Section",
   "Licitaciones": "Tenders",
   "en el último reporte": "in the latest report",
   "Proceso Abierto": "Open process",
   "con apertura activa": "with an active opening",
   "BORA · Adjudicaciones": "BORA · Awards",
   "Adjudicadas": "Awarded",
   "Adjudicado": "Awarded",
   "CUIT identificado": "CUIT identified",
   "TGN · Tesorería": "TGN · Treasury",
   "Organismos con pagos": "Agencies with payments",
   "no confirma que el proveedor haya cobrado": "does not confirm the supplier was paid",
   "Total Publicaciones BORA": "Total BORA publications",
   "Con CUIT Extraído": "With CUIT extracted",
   "Sin CUIT (pendientes)": "Without CUIT (pending)",
   "Sin CUIT": "No CUIT",
   "Flujo Completo BORA→TGN": "Full flow BORA→TGN",
   "Flujo Completo": "Full flow",
   "⚖️ Marco normativo de los avisos": "⚖️ Legal framework of the notices",
   "Ver normas →": "See rules →",
   "Avisos evaluados": "Notices assessed",
   "Entes con régimen propio": "Bodies with their own regime",
   "Con observaciones": "With remarks",
   "Régimen: Bienes y servicios (Dec. Delegado 1023/2001):": "Regime: Goods and services (Delegated Decree 1023/2001):",
   "· Venta o subasta de bienes del Estado:": "· Sale or auction of State property:",
   "· Obra pública (Ley 13.064):": "· Public works (Law 13.064):",
   "Procedimiento: Licitación o concurso público:": "Procedure: Public tender:",
   "· Subasta:": "· Auction:",
   "· Licitación o concurso privado:": "· Restricted tender:",
   "· No identificado:": "· Not identified:",
   "· Contratación directa:": "· Direct procurement:",
   "Tipo proceso": "Process type",
   "Tipo Proceso": "Process type",
   "Régimen": "Regime",
   "Monto (módulos)": "Amount (modules)",
   "Observaciones": "Remarks",
   "Indicador de cumplimiento formal a partir del texto del aviso; no es un dictamen jurídico. Se listan los avisos con alguna observación.": "A formal compliance indicator based on the text of the notice; it is not a legal opinion. Notices with any remark are listed.",
   "Ningún aviso con observaciones.": "No notices with remarks.",
   "No se pudo cargar el análisis normativo.": "The legal analysis could not be loaded.",
   "🔗 Flujo Cruzado · BORA → Comprar → TGN": "🔗 Cross-checked flow · BORA → Comprar → TGN",
   "✕ Reset": "✕ Reset",
   "📋 Solo BORA": "📋 BORA only",
   "💵 Organismo con pagos": "💵 Agency with payments",
   "💰 Organismo con pagos TGN": "💰 Agency with Treasury payments",
   "💰 Cobró en TGN": "💰 Paid by Treasury",
   "cobró": "paid",
   "📰 BORA Licitaciones": "📰 BORA tenders",
   "🏆 Adjudicaciones": "🏆 Awards",
   "Adjudicaciones": "Awards",
   "Aviso ID": "Notice ID",
   "Categoría": "Category",
   "Adjudicación": "Award",
   "Apertura": "Opening",
   "Unidad Ejecutora": "Executing unit",
   "📊 BORA · Categorías": "📊 BORA · Categories",
   "📊 Estado del Flujo": "📊 Flow status",
   "Trae los reportes diarios publicados (se generan desde un equipo en Argentina)": "Fetches the published daily reports (generated on a computer in Argentina)",
   "Ya estaban cargados todos los reportes publicados": "All published reports were already loaded",
   "✅ Datos actualizados": "✅ Data updated",
   "Elegir otro día →": "Choose another day →",
   "Fuente: reportes publicados en el repositorio del proyecto": "Source: reports published in the project repository",
   "❌ Error en el ciclo": "❌ Error in the cycle",
   "❌ Error de conexión": "❌ Connection error",
   "Sin registros para este filtro.": "No records for this filter.",
   "🤖 Explicar con IA (máx. 10 por día)": "🤖 Explain with AI (max. 10 per day)",
   "Crédito pagado por el organismo en el año (Presupuesto Abierto), no un pago a este proveedor": "Budget paid by the agency during the year (Presupuesto Abierto), not a payment to this supplier",
   "🤖 Explicación (Claude)": "🤖 Explanation (Claude, in Spanish)",
   "No se pudo conectar con el servicio de IA.": "Could not connect to the AI service.",
   "Sin categoría": "No category",
   "Sin reporte para este día.": "No report for this day.",
   "Documentación - Monitor XAI": "Documentation - XAI Monitor",
   "📖 Guía de Uso del Monitor XAI": "📖 XAI Monitor user guide",
   "🚀 Operación del Sistema": "🚀 Operating the system",
   "En": "In",
   "pulse 🚀 Actualizar datos en vivo (trae los reportes publicados)": "press 🚀 Update data now (fetches the published reports)",
   "visualice los resultados": "view the results",
   "Ordene por Índice para identificar casos críticos": "Sort by Index to identify critical cases",
   "🔍 Interpretación de Riesgo": "🔍 Reading the risk",
   "Índice (0-10):": "Index (0-10):",
   "puntaje de los indicadores de riesgo que se activaron": "score of the risk indicators that were triggered",
   "Alto (7 o más):": "High (7 or more):",
   "conviene revisar el aviso con prioridad": "the notice should be reviewed first",
   "Medio (4 a 6,99):": "Medium (4 to 6.99):",
   "requiere revisión; toda Contratación Directa queda al menos en Medio": "needs review; every direct procurement is at least Medium",
   "Bajo (menos de 4):": "Low (below 4):",
   "no se activó ningún indicador de la matriz": "no indicator in the matrix was triggered",
   "🔬 Los 7 Escenarios de la Matriz XAI": "🔬 The 7 scenarios of the XAI matrix",
   "Escenario": "Scenario",
   "Mecanismo de Transferencia": "Transfer mechanism",
   "Peso": "Weight",
   "📄 Fundamentación Académica": "📄 Academic basis",
   "Esta herramienta implementa la investigación del": "This tool implements the research of",
   "sobre la": "on",
   "Referencia:": "Reference:",
   "📥 Descargar Artículo Original (Ph.D. Monteverde)": "📥 Download the original article (Ph.D. Monteverde)",
   "📖 Descargar Instructivo de Uso": "📖 Download the instructions",
   "📘 Manual de Usuario (Español)": "📘 User manual (Spanish)",
   "👤 Sobre el Autor": "👤 About the author",
   "Estado del sistema - Monitor XAI": "System status - XAI Monitor",
   "🩺 Estado del sistema": "🩺 System status",
   "Hora de Argentina:": "Argentina time:",
   "ver en JSON": "view as JSON",
   "Último reporte": "Latest report",
   "📥 Descargar Excel": "📥 Download Excel",
   "Reportes en disco": "Reports on disk",
   "Base de datos": "Database",
   "Conectada": "Connected",
   "IA": "AI",
   "Activa": "Active",
   "Análisis en vivo": "Live analysis",
   "Sin ejecuciones desde el último reinicio": "Not run since the last restart",
   "Protección de reportes": "Report protection",
   "Fuentes del último reporte (filas por hoja)": "Sources of the latest report (rows per sheet)",
   "Días hábiles sin reporte (últimos 30 días)": "Business days without a report (last 30 days)",
   "Ninguno: todos los días hábiles tienen reporte.": "None: every business day has a report.",
   "Sin reportes": "No reports",
   "Último intento con error": "Last attempt failed",
   "Se generan desde el equipo en Argentina (tools/actualizar_desde_pc.py) y se traen con Actualizar datos en vivo o desde Carga de Datos.": "They are generated on the computer in Argentina (tools/actualizar_desde_pc.py) and fetched with Update data now or from Data loading.",
   "⚖️ Marco normativo de las contrataciones nacionales": "⚖️ Legal framework of national procurement",
   "Cada aviso del BORA se cruza con el régimen legal que le corresponde. El resultado aparece en": "Each BORA notice is matched to the legal regime that applies to it. The result appears in",
   "y en": "and in",
   "Qué se evalúa": "What is assessed",
   "Régimen material:": "Subject regime:",
   "bienes y servicios (Dec. Delegado 1023/2001), obra pública (Ley 13.064) o concesión (Leyes 17.520 / 23.696), según la categoría y el texto del aviso.": "goods and services (Delegated Decree 1023/2001), public works (Law 13.064) or concession (Laws 17.520 / 23.696), according to the category and text of the notice.",
   "Ámbito subjetivo:": "Who it applies to:",
   "el Dec. 1023/2001 rige para la Administración Nacional (art. 8, inc. a, Ley 24.156). Empresas y sociedades del Estado, el Poder Judicial, el Poder Legislativo y las universidades contratan con regímenes propios: esos avisos se señalan y no se evalúan contra el Dec. 1030/2016.": "Decree 1023/2001 applies to the National Administration (art. 8, para. a, Law 24.156). State-owned companies, the Judiciary, the Legislature and universities contract under their own regimes: those notices are flagged and not assessed against Decree 1030/2016.",
   "Procedimiento de selección:": "Selection procedure:",
   "licitación o concurso público o privado, contratación directa (se pide verificar la causal del art. 25, inc. d, Dec. 1023/2001) o subasta.": "public or restricted tender, direct procurement (the ground in art. 25, para. d, Decree 1023/2001 must be checked) or auction.",
   "Monto en módulos:": "Amount in modules:",
   "Controles transversales:": "Cross-cutting checks:",
   "transparencia activa (Ley 27.275), declaración jurada de intereses (Dec. 202/2017), habilidad fiscal (RG AFIP 4164/2017) y programa de integridad cuando el contrato lo aprueba una autoridad de rango no menor a ministro (Ley 27.401, art. 24).": "active transparency (Law 27.275), sworn declaration of interests (Decree 202/2017), tax eligibility (AFIP General Resolution 4164/2017) and an integrity programme when the contract is approved by an authority of at least ministerial rank (Law 27.401, art. 24).",
   "⚠️ Es un indicador de cumplimiento formal construido a partir del texto del aviso, no un dictamen jurídico.": "⚠️ This is a formal compliance indicator built from the text of the notice, not a legal opinion.",
   "📚 Normas": "📚 Rules",
   "Norma": "Rule",
   "Materia": "Subject",
   "Ámbito": "Scope"
  };
  const R = [
    [/^Empresa o sociedad del Estado \(art\. 8, inc\. b, Ley 24\.156\): no se evalúa contra el Dec\. 1030\/2016\.$/, "State-owned company (art. 8, para. b, Law 24.156): not assessed against Decree 1030/2016."],
    [/^hasta (\d{4}-\d{2}-\d{2})$/, "through $1"],
    [/^hasta (\d{4}-\d{2})$/, "through $1"],
    [/^publicado hasta (\d{4}-\d{2}-\d{2})$/, "published through $1"],
    [/^descargada el (\d{4}-\d{2}-\d{2})$/, "downloaded on $1"],
    [/^al (\d{4}-\d{2}-\d{2})$/, "as of $1"],
    [/^generado el (\d{4}-\d{2}-\d{2})$/, "generated on $1"],
    [/^consultadas hasta (\d{4}-\d{2}-\d{2})$/, "queried through $1"],
    [/^revisado el (\d{4}-\d{2}-\d{2})$/, "reviewed on $1"],
    [/^última publicada el (\d{4}-\d{2}-\d{2})$/, "latest published on $1"],
    [/^última sesión publicada: (\d{4}-\d{2}-\d{2})$/, "latest session published: $1"],
    [/^(\d+) coincidencias$/, "$1 matches"],
    [/^(\d+) reportes guardados\.$/, "$1 reports saved."],
    [/^(\d+) vectores$/, "$1 vectors"],
    [/^ejercicios? (\d{4}(?:-\d{4})?)$/, "fiscal year $1"],
    [/^ejercicio (\d{4}), consolidado al (.+)$/, "fiscal year $1, consolidated as of $2"],
    [/^ejercicio (\d{4}) cerrado$/, "fiscal year $1, closed"],
    [/^ejercicio (\d{4}) al (\d+) Diciembre (\d{4})$/, "fiscal year $1 as of $2 December $3"],
    [/^expedientes (\d{4}-\d{4})$/, "bills $1"],
    [/^año (\d{4})$/, "year $1"],
    [/^Período (\d+) (\S+) al (\S+)$/, "Session $1, $2 to $3"],
    [/^recibo de Enero (\d{4})$/, "January $1 pay slip"],
    [/^crédito vigente (\d{4}) al (\S+)$/, "current appropriation $1 as of $2"],
    [/^dic-(\d{4}) a mar-(\d{4})$/, "Dec $1 to Mar $2"],
    [/^archivo local (.+)$/, "local file $1"],
    [/^Cargadas (\d+) de las (\d+) resoluciones del informe\.$/, "$1 of the $2 resolutions in the report are loaded."],
    [/^Hola (.*), usá alguno de estos alias para transferir desde tu homebanking o billetera virtual:$/, 'Hello $1, use one of these aliases to transfer from your online banking or digital wallet:'],
    [/^El (\S+) no hubo bajada de Comprar\.gob\.ar: se muestran los procesos del (\S+)\.$/, 'There was no Comprar.gob.ar download on $1: processes from $2 are shown.'],
    [/^Último día publicado:(.*)$/, 'Latest published day:$1'],
    [/^· (\d+) archivos en el repositorio$/, '· $1 files in the repository'],
    [/^✅ (\d+) archivo\(s\) nuevo\(s\) o actualizado\(s\)$/, '✅ $1 new or updated file(s)'],
    [/^(\d+) respaldo\(s\) guardado\(s\)$/, '$1 backup(s) saved'],
    [/^(\S+) · (\d+) consultas por día$/, '$1 · $2 queries per day'],
    [/^\. Catálogo revisado el (\S+) ·$/, '. Catalogue reviewed on $1 ·'],
    [/^módulo de \$(\S+) \((.*)\)\. Los topes por procedimiento .*$/, 'module of $$$1 ($2). Thresholds by procedure (art. 27, Decree 1030/2016) are not checked: the consolidated text in force after Decree 666/2024 could not be confirmed. They can be loaded in the variable'],
  ];

  const originales = new WeakMap();   // nodo o elemento → texto en español
  let lang = 'es';

  function traducir(txt) {
    if (txt[0] === '[') {             // etiquetas de un gráfico, guardadas como lista
      try { return JSON.stringify(JSON.parse(txt).map(x => typeof x === 'string' ? traducir(x) : x)); } catch (e) {}
    }
    const limpio = txt.replace(/\s+/g, ' ').trim();
    if (!limpio) return txt;
    let en = Object.prototype.hasOwnProperty.call(T, limpio) ? T[limpio] : undefined;
    if (en === undefined) {
      for (const [re, por] of R) if (re.test(limpio)) { en = limpio.replace(re, por); break; }
    }
    if (en === undefined) return txt;
    return txt.match(/^\s*/)[0] + en + txt.match(/\s*$/)[0];
  }

  // Números escritos a la argentina → formato inglés (28.975 → 28,975 · 12,5% → 12.5%).
  // Lo que ya está en formato inglés (1,234) no se toca.
  const numeros = t => t
    .replace(/(?<![\d.,])[1-9]\d{0,2}(?:\.\d{3})+(?:,\d+)?(?!\d|[.,]\d)/g, n => n.replace(/[.,]/g, c => c === '.' ? ',' : '.'))
    .replace(/(?<![\d.,])(\d+),(\d{1,2}|\d{4,})(?!\d|,\d)/g, '$1.$2');
  const aIngles = txt => {
    const en = traducir(txt);
    if (txt[0] === '[') {
      try { return JSON.stringify(JSON.parse(en).map(x => typeof x === 'string' ? numeros(x) : x)); } catch (e) {}
    }
    return numeros(en);
  };

  const fuera = el => !el || el.closest('script,style,[data-no-i18n]' + (CFG.excluir ? ',' + CFG.excluir : ''));

  function campo(obj, clave, leer, escribir) {
    const guardados = originales.get(obj) || {};
    const actual = leer();
    // Si la página reescribió el texto, ese es el nuevo original
    if (!guardados[clave] || (actual !== guardados[clave].es && actual !== guardados[clave].en))
      guardados[clave] = { es: actual, en: aIngles(actual) };
    originales.set(obj, guardados);
    const nuevo = guardados[clave][lang];
    if (nuevo !== actual) escribir(nuevo);
  }

  function nodo(n) {
    if (n.nodeType === 3) {
      if (!fuera(n.parentElement)) campo(n, 'txt', () => n.nodeValue, v => { n.nodeValue = v; });
      return;
    }
    if (n.nodeType !== 1 || fuera(n)) return;
    for (const a of ['title', 'placeholder'])
      if (n.hasAttribute(a)) campo(n, a, () => n.getAttribute(a), v => n.setAttribute(a, v));
    n.childNodes.forEach(nodo);
  }

  // Texto dibujado en canvas (ejes, globos y rótulos de los gráficos): no pasa por el DOM
  const pincel = window.CanvasRenderingContext2D && window.CanvasRenderingContext2D.prototype;
  if (pincel) {
    const pintar = pincel.fillText;
    const hechos = new Map();
    pincel.fillText = function (t, ...resto) {
      if (lang === 'en' && typeof t === 'string' && !fuera(this.canvas)) {
        if (!hechos.has(t)) hechos.set(t, aIngles(t).replace(/\bbillones\b|\bbill\.(?!\w)/g, 'trillion'));
        t = hechos.get(t);
      }
      return pintar.call(this, t, ...resto);
    };
  }

  // Los gráficos en canvas: se traducen las etiquetas antes de cada dibujo
  if (window.Chart) Chart.register({
    id: 'i18n',
    beforeUpdate(chart) {
      const d = chart.data;
      if (d.labels) campo(d, 'labels', () => JSON.stringify(d.labels), v => { d.labels = JSON.parse(v); });
      d.datasets.forEach(s => { if (s.label) campo(s, 'label', () => s.label, v => { s.label = v; }); });
    },
  });

  // Botones ES / EN: si la página no los trae, se agregan al encabezado
  function botones() {
    if (document.querySelector('.lang-btn')) return;
    const estilo = document.createElement('style');
    estilo.textContent = '.lang-switch{display:inline-flex;gap:4px;margin-left:10px;vertical-align:middle}' +
      '.lang-switch.flota{position:fixed;top:10px;right:12px;z-index:9999}' +
      '.lang-btn{background:#fff;border:1px solid #64748b;color:#334155;border-radius:6px;padding:3px 9px;font-size:11px;font-weight:600;cursor:pointer}' +
      '.lang-btn[aria-pressed=true]{background:#334155;color:#fff}';
    document.head.appendChild(estilo);
    const caja = document.createElement('div');
    caja.className = 'lang-switch';
    caja.setAttribute('data-no-i18n', '');
    caja.setAttribute('role', 'group');
    caja.setAttribute('aria-label', 'Idioma / Language');
    caja.innerHTML = '<button type="button" class="lang-btn" data-lang="es">ES</button><button type="button" class="lang-btn" data-lang="en">EN</button>';
    const donde = CFG.donde && document.querySelector(CFG.donde);
    if (!donde) caja.classList.add('flota');
    (donde || document.body).appendChild(caja);
  }

  // Los enlaces a páginas que ya son bilingües llevan el idioma elegido
  function enlaces() {
    (CFG.enlaces || []).forEach(ruta => document.querySelectorAll('a[href^="' + ruta + '"]').forEach(a => {
      const u = new URL(a.getAttribute('href'), location.href);
      if (u.pathname !== ruta) return;
      if (lang === 'en') u.searchParams.set('lang', 'en'); else u.searchParams.delete('lang');
      a.setAttribute('href', u.pathname + u.search + u.hash);
    }));
  }

  const titulo = document.title;
  function poner(nuevo) {
    lang = nuevo;
    document.documentElement.lang = nuevo;
    try { localStorage.setItem('lang', nuevo); } catch (e) {}
    nodo(document.body);
    document.title = nuevo === 'en' ? traducir(titulo) : titulo;
    document.querySelectorAll('.lang-btn').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === nuevo));
    enlaces();
    if (window.Chart) Object.values(Chart.instances).forEach(c => c.update());
    if (CFG.manual && typeof window[CFG.manual] === 'function') window[CFG.manual](nuevo);
  }

  function iniciar() {
    botones();
    new MutationObserver(cambios => {
      if (lang === 'es') return;
      for (const c of cambios) {
        if (c.type === 'childList') c.addedNodes.forEach(nodo);
        else nodo(c.target);
      }
    }).observe(document.body, { subtree: true, childList: true, characterData: true,
                                attributes: true, attributeFilter: ['title', 'placeholder'] });
    document.querySelectorAll('.lang-btn').forEach(b => b.addEventListener('click', () => poner(b.dataset.lang)));
    let inicial = new URLSearchParams(location.search).get('lang');
    if (!inicial) { try { inicial = localStorage.getItem('lang'); } catch (e) {} }
    poner(inicial === 'en' ? 'en' : 'es');
    window.ponerIdioma = poner;
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
