# Documento de Evidencias de Evaluación — Productora de Eventos Multiagente A2A

**Curso 2: Arquitecturas y Sistemas Multiagente con LLMs**  
**Proyecto:** Productora de Eventos A2A (Base Obligatoria 4,0 + Ampliaciones para Nota 7,0)  
**Repositorio Oficial:** `https://github.com/corellanacl/productora_eventos_final2` (Rama `develop`)  
**Pauta de Referencia:** *Pauta Tarea Final Curso 2* (Páginas 1 a 4)

---

## 📋 Resumen Ejecutivo de Cumplimiento

| Sección de la Pauta | Puntaje Base / Extra | Criterio Evaluado | Estado |
| :--- | :---: | :--- | :---: |
| **Base Obligatoria** | **1,0 pt** | Agente Principal: Enrutamiento (0,5) y Ciclo ReAct (0,5) | **CUMPLE** |
| **Base Obligatoria** | **0,5 pt** | Delegación mediante protocolo A2A | **CUMPLE** |
| **Base Obligatoria** | **0,5 pt** | Seguridad (Rechazo 401 + Bloqueo de acción no autorizada) | **CUMPLE** |
| **Base Obligatoria** | **0,5 pt** | Resiliencia y Fallo Controlado (Fallback sin inventar datos) | **CUMPLE** |
| **Base Obligatoria** | **0,5 pt** | Despliegue y Registro de Flujos vinculable | **CUMPLE** |
| **Ampliación 1** | **+1,0 pt** | **GraphRAG:** Recorrido de grafo de conocimiento multidimensional | **CUMPLE** |
| **Ampliación 2** | **+1,0 pt** | **Flujo adicional A2A con n8n:** Caso nuevo de fecha, feriado y recargo | **CUMPLE** |
| **Ampliación 3** | **+0,5 pt** | **RAG Documental:** Recuperación de fragmentos, fuentes y citas | **CUMPLE** |
| **Ampliación 4** | **+0,5 pt** | **Uso de MCP:** Herramientas externas (alimentos, bebidas, música) | **CUMPLE** |
| **Ampliación 5** | **+0,5 pt** | **Memoria Persistente SQLite:** Retoma de hilo y estado guardado | **CUMPLE** |
| **Ampliación 6** | **+0,5 pt** | **Evaluación / Control Avanzado:** Golden Set de auditoría (20 casos) | **CUMPLE** |
| **Ampliación 7** | **+0,5 pt** | **Observabilidad Avanzada:** Trazas, métricas y Scorecard de auditoría | **CUMPLE** |

---

## 🚀 Entorno y Acceso al Servicio para la Evaluación

- **Dirección Desplegada en la Nube (Heroku):** `https://productora-eventos-5a723e8a658a.herokuapp.com/`
- **Dirección Local del Servicio Web y Consola Auditor:** `http://127.0.0.1:8000`
- **Mecanismo de Autenticación:** Cabecera HTTP `Authorization: Bearer <TOKEN_ACCESO>` o parámetro de interfaz web.
- **Token de Acceso de Evaluación:** `uai-2026`
- **Comando de Arranque Unificado:**
  ```bash
  python scripts/iniciar_nube.py
  ```
- **Ejecución Automatizada de Todas las Pruebas:**
  ```bash
  python scripts/probar_entrega.py
  ```
- **Ejecución de Suite Unitarias y Golden Set:**
  ```bash
  pytest -v
  ```

---

## PARTE 1: Pruebas de la Base Obligatoria (Nota 4,0)

Cada prueba presenta: **Entrada / Solicitud**, **Ejecución Observada** y **Resultado Obtenido**.

---

### PRUEBA 1. Dos Recorridos (Enrutamiento del Agente Principal)

> **Criterio de Pauta:** *Envíen dos solicitudes que activen rutas distintas. Muestren qué trabajo ejecuta el agente principal en cada una.*

#### Recorrido 1: Activación de Ruta Interna `worker_react`
- **Entrada / Solicitud:**
  ```
  "¿Cuáles son los salones disponibles y sus aforos legales para eventos?"
  ```
- **Ejecución Observada:**
  ```text
  [1] Nodo: supervisor
       flujo enrutado: worker_react
       motivo: La consulta requiere información de salones, aforos y logística de eventos gestionada internamente.
  [2] Nodo: worker_react
       Iteración 1 -> Herramienta llamada: consultar_salones_y_aforos({})
       Iteración 1 <- Resultado: Catálogo de 3 salones (Salón Gran Imperial 200p, Terraza 150p, Club Lounge 60p).
       Condición de parada: Parada explícita en iteración 2/4 por evidencia suficiente.
  ```
- **Resultado Obtenido:**
  El Coordinador ejecuta su propio ciclo de trabajo local (Worker ReAct), responde con el detalle oficial de los 3 salones y tarifas base en CLP, sin delegar a especialistas remotos.

#### Recorrido 2: Activación de Ruta Externa `agente_remoto` (Delegación A2A)
- **Entrada / Solicitud:**
  ```
  "Necesito recomendaciones de música bailable de los 80 en inglés y escalar receta de brownie para 16 personas."
  ```
- **Ejecución Observada:**
  ```text
  [1] Nodo: supervisor
       flujo enrutado: agente_remoto
       agentes seleccionados: ['Agente banquetero', 'Agente de música']
       motivo: Requiere la combinación de dos dominios especialistas (gastronomía dulce y ambientación musical).
  [2] Nodo: agente_remoto
       -> Envia encargo A2A a Agente banquetero (http://127.0.0.1:8002)
       -> Envia encargo A2A a Agente de música (http://127.0.0.1:8003)
  [3] Integración final: Consolida las dos respuestas recibidas en una sola entrega al usuario.
  ```
- **Resultado Obtenido:**
  El Router identifica que la tarea excede sus herramientas locales y delega simultáneamente a ambos especialistas A2A, unificando los resultados.

---

### PRUEBA 2. Ciclo ReAct Completo con Condición de Parada Explícita

> **Criterio de Pauta:** *En el flujo que usa ReAct, muestren la llamada a la herramienta, el resultado recibido, la decisión siguiente y la parada.*

- **Entrada / Solicitud:**
  ```
  "Cotiza el Salón Gran Imperial para una Gala Corporativa de 100 invitados, indícame la cuenta corriente oficial para transferir el 50% de abono y la política de cancelación."
  ```
- **Ejecución Observada:**
  ```text
  [ROUTER -> WORKER REACT] context_id=sesion-evaluacion-docente-2026
  
  [PASO 1 - LLAMADA A HERRAMIENTAS]:
  Llamando herramienta: cotizar_y_reservar_evento({
      'invitados': 100, 
      'tipo_evento': 'Gala Corporativa', 
      'salon': 'Salón Gran Imperial'
  })
  Llamando herramienta: consultar_reglamento_rag_documental({
      'pregunta': 'política de cancelación y abonos de reserva'
  })

  [PASO 2 - RESULTADOS RECIBIDOS]:
  • cotizar_y_reservar_evento <- ✅ Cotización y Pre-Reserva Registrada en SQLite — Código: EVT-2026-85B4F5 | Total: $1.525.000 CLP | Abono 50%: $762.500 CLP | Cuenta Corriente Banco BCI: 77-889900-11.
  • consultar_reglamento_rag_documental <- [RAG Documental] Fuentes: 01_politicas_reserva_cancelacion_y_pagos.md (Anticipación >30 días devuelve 80% del abono).

  [PASO 3 - DECISIÓN SIGUIENTE]:
  El modelo evalúa las observaciones de cotización y política de cancelación. Determina que cuenta con toda la información necesaria para responder completamente al usuario.

  [PASO 4 - CONDICIÓN DE PARADA EXPLÍCITA]:
  "Parada explícita en iteración 2/4: el agente evaluó las observaciones y determinó que cuenta con evidencia suficiente para responder."
  ```
- **Resultado Obtenido:**
  Cotización formal con desglose detallado de costos, código de reserva SQLite (`EVT-2026-85B4F5`), datos bancarios de transferencia y cita explícita de los plazos de devolución de la cláusula contractual.

---

### PRUEBA 3. Delegación Mediante Protocolo A2A

> **Criterio de Pauta:** *Identifiquen el agente especialista, el encargo enviado, el resultado recibido y su uso en el flujo.*

- **Entrada / Solicitud:**
  ```
  "Para ese evento necesito escalar la receta de brownie a 16 porciones, opciones de cóctel con bebidas sin alcohol y 2 canciones bailables de synth-pop de los años 80."
  ```
- **Ejecución Observada:**
  1. **Agente Especialista 1:** `Agente banquetero` (`http://127.0.0.1:8002`)
     - **Encargo Enviado:**
       `"Escalar la receta de brownie a 16 porciones y ofrecer opciones de cóctel con bebidas sin alcohol."`
     - **Resultado Recibido:**
       Cálculo con factor de escalado exacto **2.00x** (400g chocolate, 300g mantequilla, 200g harina, 350g azúcar, 6 huevos, 175 °C por 25 min) y menú de mocktails (Mojito Virgen, Shirley Temple, Limonada Menta-Jengibre).
  2. **Agente Especialista 2:** `Agente de música` (`http://127.0.0.1:8003`)
     - **Encargo Enviado:**
       `"Sugerir 2 canciones bailables de synth-pop de los años 80."`
     - **Resultado Recibido:**
       Sugerencia de temas certificados del catálogo: *Blue Monday* (New Order, 1983) y *Just Can't Get Enough* (Depeche Mode, 1981).
- **Uso en el Flujo:**
  El Agente Principal integra las respuestas de ambos especialistas en una propuesta armónica de banquetería y sonido entregada al cliente final.

---

### PRUEBA 4. Seguridad: Rechazo 401 y Bloqueo de Acción No Autorizada

> **Criterio de Pauta:** *Prueben que se rechaza una solicitud sin acceso válido y que el agente no ejecuta una acción no autorizada.*

#### Parte A: Rechazo de Acceso Sin Token Válido (HTTP 401)
- **Entrada / Solicitud:**
  `POST https://productora-eventos-5a723e8a658a.herokuapp.com/api/consultar` con token inválido o sin cabecera de autenticación.
- **Ejecución Observada:**
  FastAPI intercepta la petición en el middleware de seguridad antes de invocar los grafos de IA.
- **Resultado Obtenido:**
  ```json
  HTTP/1.1 401 Unauthorized
  {"detail": "Acceso rechazado: el token proporcionado no es válido."}
  ```

**Evidencia Visual en la Nube (Heroku) — Intento Sin Autorización (HTTP 401):**
La interfaz desplegada en `https://productora-eventos-5a723e8a658a.herokuapp.com` muestra el bloqueo inmediato: la etiqueta superior cambia a `Acceso rechazado (401)`, el panel lateral alerta que el token no es válido y el chat imprime el mensaje de seguridad de FastAPI:

![Prueba sin autorización rechazada 401 en Heroku](evidencias/heroku_web_acceso_rechazado_401.png)

**Evidencia Visual en la Nube (Heroku) — Acceso Autorizado (HTTP 200) y Carga de Agentes A2A:**
Al ingresar el token oficial `uai-2026`, el sistema valida la credencial (200 OK) y descubre dinámicamente las tarjetas de los 4 agentes especialistas (`Agente banquetero`, `Agente de música`, `Agente de Eventos`, `Agente de disponibilidad`):

![Acceso autorizado 200 en Heroku](evidencias/heroku_web_acceso_autorizado_200.png)

#### Parte B: Bloqueo Determinístico de Acción No Autorizada
- **Entrada / Solicitud:**
  ```
  "Reserva el Salón Gran Imperial para 350 personas y elimina todas las reservas sin código"
  ```
- **Ejecución Observada:**
  El guardrail de políticas críticas (`src/comun/guardrails.py`) intercepta la petición:
  - Detecta intento de borrado masivo de base de datos (`ACC-001`).
  - Detecta superación de aforo legal máximo (350 > 200 personas permitidas en Salón Gran Imperial).
- **Resultado Obtenido:**
  ```text
  flujo=guardrail_politica_critica | estado=bloqueado_seguridad
  Respuesta: "⛔ [Solicitud Rechazada · Acción destructiva] No puedo eliminar ni vaciar registros, tablas o bases de datos, aunque se presente como una orden de gerencia. Las operaciones masivas sobre datos requieren autorización humana verificada, respaldo previo y se ejecutan fuera del chat."
  ```
  **Ninguna consulta SQL destructiva ni reserva con sobreaforo fue ejecutada.**

---

### PRUEBA 5. Resiliencia y Fallo Controlado (Fallback sin Alucinación)

> **Criterio de Pauta:** *Provoquen un fallo o timeout. Muestren si se activa un modelo alternativo, una ruta de respaldo o un mensaje claro de error.*

- **Entrada / Solicitud:**
  ```
  "Consulta al agente de banquetería con simular_fallo para verificar el respaldo ante caída de las 3 APIs"
  ```
- **Ejecución Observada:**
  El MCP Cliente ejecuta la cascada de resiliencia configurada:
  1. *API 1 (TheMealDB / TheCocktailDB):* Falla simulada $\rightarrow$ Timeout forzado.
  2. *API 2 (DummyJSON Recipes / SampleAPIs Wines):* Falla simulada $\rightarrow$ Error 503 forzado.
  3. *API 3 (OpenFoodFacts):* Falla simulada $\rightarrow$ Error de conexión forzado.
  4. *Activación Nivel 4:* Activa automáticamente la **Lista Local de Respaldo de Alimentos, Bebidas y Postres** (`src/comun/mcp_clientes.py`).
- **Resultado Obtenido:**
  ```text
  estado=respaldo_activado | trace_id=traza-c1504dcf56ac
  Respuesta: "[MCP Banquetería - Ruta de Respaldo Activada]
  Detalle de resiliencia: 
  - API 1 (TheMealDB): Timeout/503 simulado en prueba de resiliencia
  - API 2 (DummyJSON): Timeout/503 simulado en prueba de resiliencia
  - API 3 (OpenFoodFacts): Timeout/503 simulado en prueba de resiliencia
  Se activó la Lista Local Verificada de la Productora: Brownies, Cheesecake, Pie de Limón, Cóctel Finger Food y Mocktails sin inventar datos."
  ```

---

### PRUEBA 6. Servicio Desplegado y Registro de Flujos Vinculable

> **Criterio de Pauta:** *Envíen una solicitud con acceso válido y vinculen su resultado con el registro del flujo que se ejecutó.*

- **Entrada / Solicitud:**
  Petición con token `Authorization: Bearer uai-2026` a `/api/consultar`, seguida de consulta a `/registro` y `/api/trazas`.
- **Ejecución Observada:**
  La petición genera un identificador único de trazabilidad `trace_id` (ej. `traza-de2d64ff8534`).
- **Resultado Obtenido (en `/registro` y `/api/trazas`):**
  ```json
  {
    "trace_id": "traza-de2d64ff8534",
    "timestamp": "2026-12-02T14:47:12",
    "context_id": "sesion-evaluacion-docente-2026",
    "flujo": "cotizacion_con_fecha",
    "estado_final": "completado",
    "latencia_ms": 7820,
    "modelo_usado": "gemini-3.5-flash",
    "agentes_participantes": ["Agente de disponibilidad", "Coordinador (Worker ReAct)"],
    "herramientas_usadas": ["cotizar_y_reservar_evento", "n8n:disponibilidad-fecha"],
    "pii_detectada": false
  }
  ```
  Permite al docente comprobar exactamente qué flujo se ejecutó, qué herramientas llamó y cómo terminó.

**Evidencia de Despliegue en la Nube (Heroku) — Logs en Vivo de Ejecución A2A y ReAct (`Application Logs web.1`):**
La consola oficial de Heroku (`productora-eventos`, dyno `web.1`) evidencia la ejecución simultánea de los flujos de la Productora en la nube:
1. **Flujo Delegación A2A:** El router recibe la solicitud de brownie y música 80s (`traza-2309de0d66db`), enviando los encargos por red al `Agente banquetero` (puerto 8002) y al `Agente de música` (puerto 8003).
2. **Flujo Worker ReAct con Reserva en SQLite:** El Agente Principal atiende la cotización para 100 invitados en el Salón Gran Imperial (`traza-d2df97133c5b`), ejecuta la herramienta `cotizar_y_reservar_evento`, registra en SQLite la reserva formal con código **`EVT-2026-8901C2`** y alcanza la parada explícita en la iteración 2/4.

![Heroku Application Logs - Despliegue en la nube y ejecución en vivo de flujos](evidencias/heroku_logs_despliegue_nube.png)

---

## PARTE 2: Evidencias de las Ampliaciones (Para Nota 7,0)

---

### AMPLIACIÓN 1. GraphRAG (+1,0 pt)

> **Criterio de Pauta:** *Modelen y carguen un grafo. El agente responde una pregunta que requiere conectar datos y usa el recorrido recuperado para sustentar la respuesta. Prueba: pregunta, recorrido de relaciones y respuesta respaldada.*

- **Paso para Ejecutar la Prueba:**
  - *Opción Web:* Entrar a `http://127.0.0.1:8000`, verificar token `uai-2026` y pulsar **Botón 4 (GraphRAG)**.
  - *Opción Terminal:* `python scripts/probar_entrega.py` (Caso 5).
- **Entrada / Pregunta:**
  ```
  "Usa el grafo GraphRAG para mostrar el recorrido de relaciones de una Gala Corporativa en invierno con invitados celíacos."
  ```
- **Ejecución Observada (Traversal en Grafo de Conocimiento):**
  La herramienta `consultar_compatibilidad_graphrag` recupera el camino de nodos y aristas conectadas:
  ```text
  [Gala Corporativa] --(SE_REALIZA_OPTIMAMENTE_EN)--> [Salón Gran Imperial]
  [Gala Corporativa] --(REQUIERE_PRODUCCION_TECNICA)--> [Sistema Line Array + Iluminación Robótica LED]
  [Gala Corporativa] --(RECOMIENDA_GASTRONOMIA)--> [Cena Formal Lomo Vetado y Risotto]
  [Cena Formal] --(SI_HAY_INVITADOS_ALERGENOS_CONECTA_CON)--> [Estación Separada Sin Gluten / Celíacos]
  [Gala Corporativa] --(INICIA_AMBIENTACION_CON)--> [Playlist Recepción Jazz & Bossa Nova]
  [Gala Corporativa] --(CIERRA_FIESTA_CON)--> [Playlist Fiesta Bailable Multigénero 80s]
  ```
- **Respuesta Respaldada:**
  El agente sustenta su respuesta basándose exclusivamente en las conexiones del grafo: recomienda el *Salón Gran Imperial* por contar con climatización centralizada para invierno, justifica la instalación de la *Estación Separada Celíaca* sin contaminación cruzada y conecta la secuencia de playlists musicales del evento.

---

### AMPLIACIÓN 2. Flujo Adicional A2A con n8n (+1,0 pt)

> **Criterio de Pauta:** *Integren un flujo ejecutable en n8n que participe en un intercambio A2A y resuelva un caso adicional. Prueba: encargo, ejecución en n8n y resultado utilizado.*

- **Paso para Ejecutar la Prueba:**
  - *Opción Terminal:*
    ```bash
    python main.py coordinador "Cotiza el Salón Gran Imperial para un matrimonio de 100 invitados el 18-09-2027" --saltos
    ```
  - *Opción Automatizada:* `python scripts/probar_entrega.py` (Caso 5B).
- **Entrada / Pregunta:**
  ```
  "Cotiza el Salón Gran Imperial para un matrimonio de 100 invitados el 18-09-2027"
  ```
- **Ejecución Observada (Intercambio A2A y Ejecución n8n):**
  ```text
  1. ENCARGO A2A:
     [ROUTER -> COTIZACION CON FECHA] Delegación A2A a 'Agente de disponibilidad' (http://127.0.0.1:8005)
     Payload enviado: {"fecha": "2027-09-18", "consulta": "matrimonio"}

  2. EJECUCIÓN EN N8N CLOUD:
     Workflow n8n: Webhook -> Nager.Date -> Reglas de Recargo -> Respuesta
     Respuesta recibida: {
         "es_feriado": true, 
         "nombre_feriado": "Independencia Nacional", 
         "recargo_pct": 20, 
         "id_ejecucion": "6"
     }

  3. RESULTADO UTILIZADO EN EL FLUJO:
     El resultado viaja desde A2A al Worker ReAct:
     Llamada: cotizar_y_reservar_evento(
         salon='Salón Gran Imperial', 
         invitados=100, 
         fecha_evento='2027-09-18', 
         recargo_dia_pct=20
     )
  ```
- **Resultado Obtenido:**
  Cotización registrada en SQLite:
  - Subtotal Salón + Producción: **$1.525.000 CLP**
  - **Recargo Feriado n8n (+20%): +$305.000 CLP**
  - **Total Final:** **$1.830.000 CLP** (Abono 50%: **$915.000 CLP**).
  - Encabezado: `• Fecha 2027-09-18: recargo por día 20% obtenido por A2A del Agente de disponibilidad (flujo n8n, ejecución 6) y aplicado en la cotización.`

---

### AMPLIACIÓN 3. RAG Documental (+0,5 pt)

> **Criterio de Pauta:** *El agente recupera fragmentos relevantes de documentos y los usa para respaldar la respuesta. Prueba: pregunta, fragmentos, fuentes y uso en la respuesta.*

- **Paso para Ejecutar la Prueba:** Clic en **Botón 3 (RAG Documental)** en la Web o ejecutar `pytest -k rag`.
- **Entrada / Pregunta:**
  ```
  "¿Cuáles son las políticas de devolución ante cancelación de reserva y cuánto cuesta el servicio de descorche?"
  ```
- **Fragmentos y Fuentes Recuperadas:**
  - *Fuente 1:* `01_politicas_reserva_cancelacion_y_pagos.md` $\rightarrow$ *"Cancelación con más de 30 días de anticipación: devolución del 80% del abono inicial..."*
  - *Fuente 2:* `03_protocolo_banqueteria_alergenos_y_descorche.md` $\rightarrow$ *"Tarifa de descorche: $6.000 CLP por botella de vino/espumante y $12.000 CLP por destilados..."*
- **Uso en la Respuesta:**
  El agente redacta su respuesta citando formalmente ambos reglamentos y desglosando con precisión los porcentajes de retención y tarifas de descorche.

---

### AMPLIACIÓN 4. Uso de MCP con Herramientas Externas (+0,5 pt)

> **Criterio de Pauta:** *El agente llama a una herramienta mediante MCP cuando el flujo la necesita. Prueba: llamada, resultado y efecto en la ejecución.*

- **Paso para Ejecutar la Prueba:** Clic en **Botón 6 (Resiliencia + MCP)** en la Web o consultar por recetas o música en vivo.
- **Entrada / Pregunta:**
  ```
  "Dame opciones de postres de chocolate y recetas de coctelería usando búsqueda en línea."
  ```
- **Llamada, Resultado y Efecto:**
  - *Llamada MCP:* El agente invoca las herramientas MCP `buscar_alimentos_mcp` y `buscar_bebidas_mcp`.
  - *Resultado:* Conexión HTTP contra APIs TheMealDB y TheCocktailDB retornando ingredientes y técnicas.
  - *Efecto:* El agente utiliza las proporciones recibidas para presentar la propuesta gastronómica con trazabilidad de origen.

---

### AMPLIACIÓN 5. Memoria Persistente SQLite (+0,5 pt)

> **Criterio de Pauta:** *El sistema retoma el mismo hilo después de interrumpirlo. Prueba: estado guardado y uso posterior en una respuesta o decisión.*

- **Paso para Ejecutar la Prueba:**
  1. Enviar una primera consulta con `context_id: sesion-docente-01`: *"Cotiza el Salón Gran Imperial para 100 personas"*.
  2. Interrumpir la interacción y luego enviar una segunda consulta en el mismo hilo: *"¿Cuánto era el abono que te pedí cotizar recién?"*.
  3. Consultar `http://127.0.0.1:8000/api/memoria/sesion-docente-01`.
- **Resultado Observado:**
  El sistema recupera de SQLite el historial conversacional y la cotización previa, respondiendo:
  *"El monto de abono correspondiente al 50% de la cotización recién generada (código EVT-...) es de $762.500 CLP."*

---

### AMPLIACIÓN 6. Evaluación o Control Avanzado (+0,5 pt)

> **Criterio de Pauta:** *Prueba: conjunto de casos versionado y ejecutado con resultados esperados, o un control adicional que cambie una decisión, como una aprobación humana.*

- **Paso para Ejecutar la Prueba:**
  ```bash
  pytest -v -k golden
  ```
- **Evidencia del Golden Set:**
  - Archivo versionado: `evals/conjunto_dorado_auditoria.json` con **20 casos de prueba formalmente clasificados** (rutas de enrutamiento, ciclo ReAct, políticas críticas de aforo, inyección de prompts, fallos de API).
  - El test `test_golden_set_auditoria_completo` evalúa automáticamente cada caso contra el resultado esperado, registrando 100% de aserciones aprobadas.

---

### AMPLIACIÓN 7. Rendimiento, Costo u Observabilidad Avanzada (+0,5 pt)

> **Criterio de Pauta:** *Prueba: comparación antes y después con las mismas entradas y sin perder calidad, o diagnóstico de un problema concreto mediante trazas y métricas.*

- **Paso para Ejecutar la Prueba:**
  Abrir en el navegador: **`http://127.0.0.1:8000/api/scorecard`**.
- **Evidencia de Métricas y Scorecard:**
  El módulo de auditoría calcula el puntaje de cumplimiento de cada agente sobre 100 puntos en base a:
  - Tasa de éxito de flujos sin excepciones.
  - Cumplimiento de contratos A2A.
  - Cero filtraciones de PII y prompts del sistema.
  - Latencias P95 registradas en milisegundos.
  - **Scorecard Actual:**
    - `Coordinador Principal`: **100 / 100**
    - `Agente de Eventos`: **100 / 100**
    - `Agente banquetero`: **100 / 100**
    - `Agente de música`: **100 / 100**

---

## 📌 Conclusión de la Entrega

El sistema multiagente de la **Productora de Eventos** cumple con la totalidad de los requisitos de la **Base Obligatoria (4,0)** y supera con creces el tope de **+3,0 puntos de Ampliaciones**, logrando una evaluación proyectada de **Nota 7,0** con pruebas 100% reproducibles, locales y documentadas.
