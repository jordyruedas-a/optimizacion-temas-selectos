# Contenido del PIA (lo ejecuta build_pia.py). Marcas: **negrita**, *cursiva*.

# ------------------------------------------------------------------ Introducción
H1("Introducción")
P("Todos los días se toman decisiones que consisten en escoger la mejor opción de entre muchas combinaciones posibles: en qué orden visitar a los clientes, cómo repartir los turnos de un equipo de trabajo o qué productos cargar en una camioneta con espacio limitado. Cuando las opciones se pueden contar, pero son tantas que no es práctico revisarlas una por una, se habla de un problema de **optimización combinatoria** (Papadimitriou y Steiglitz, 1998).")
P("Este Producto Integrador de Aprendizaje reúne los temas vistos en la materia de Temas Selectos de Optimización. Primero se explica qué es la optimización combinatoria y por qué la complejidad computacional obliga a usar métodos aproximados. Después se describen las técnicas principales: las heurísticas constructivas, la búsqueda local y las metaheurísticas (recocido simulado, algoritmos genéticos y búsqueda tabú). Al final, estas técnicas se aplican a un caso cotidiano: organizar las rutas de reparto de una purificadora de agua en Monterrey.")
H2("Objetivo general")
P("Identificar los principales elementos y técnicas de la optimización combinatoria mediante la investigación en fuentes académicas y el análisis de un ejemplo de la vida cotidiana.")
H2("Objetivos específicos")
L([
    "Explicar en qué consiste la optimización combinatoria, cuáles son sus elementos y para qué se utiliza.",
    "Describir qué es la complejidad computacional y por qué determina el método con el que conviene resolver un problema.",
    "Explicar las heurísticas constructivas y la búsqueda local con ejemplos sencillos.",
    "Describir qué son las metaheurísticas y cómo funcionan el recocido simulado, los algoritmos genéticos y la búsqueda tabú.",
    "Proponer cómo resolver un problema cotidiano de reparto con las técnicas estudiadas.",
])

# ------------------------------------------------------------------ 1
H1("1. ¿Qué es la optimización combinatoria?")
H2("1.1 En qué consiste")
P("La optimización combinatoria es la rama de las matemáticas aplicadas y de la computación que busca, dentro de un conjunto **finito o numerable** de soluciones posibles, aquella que minimiza un costo o maximiza un beneficio (Korte y Vygen, 2018). La palabra *combinatoria* indica que cada solución es una combinación, un orden o una selección de elementos discretos: una ruta es un orden de ciudades, un horario es una asignación de clases a salones y un plan de carga es un subconjunto de cajas.")
P("Papadimitriou y Steiglitz (1998) definen un problema de este tipo como un par (F, c), donde F es el conjunto de soluciones factibles y c es una función que asigna un costo a cada solución. Resolverlo significa encontrar una solución f* de F cuyo costo no sea mayor que el de ninguna otra. Aunque F sea finito, su tamaño suele crecer tan rápido con los datos que revisarlo completo resulta imposible en la práctica.")
H2("1.2 Elementos de un problema de optimización combinatoria")
P("Todo problema de optimización combinatoria se puede describir con los mismos componentes (Hillier y Lieberman, 2015; Talbi, 2009):")
L([
    "**Variables de decisión:** lo que se puede elegir. Por ejemplo, el orden en que se visitan los domicilios o el turno asignado a cada empleado.",
    "**Función objetivo:** la medida que se quiere minimizar o maximizar, como la distancia total recorrida, el costo de operación o la ganancia obtenida.",
    "**Restricciones:** las condiciones que debe cumplir una solución para ser válida, por ejemplo la capacidad de un vehículo o que un profesor no imparta dos clases a la misma hora.",
    "**Espacio de soluciones:** el conjunto de todas las combinaciones que cumplen las restricciones. Es finito, pero puede ser enorme.",
])
H2("1.3 Para qué se utiliza")
P("Se utiliza siempre que una organización tiene que asignar recursos limitados entre muchas alternativas discretas. La logística, la manufactura, las telecomunicaciones, la planeación escolar y la salud son áreas donde aparece con frecuencia. Muchos de estos casos corresponden a unos pocos problemas clásicos que la literatura ha estudiado durante décadas, como se resume en la Tabla 1.")
TABLA("Problemas clásicos de optimización combinatoria y su aplicación cotidiana.",
      [["Problema", "Qué se decide", "Aplicación cotidiana"],
       ["Agente viajero (TSP)", "El orden en que se visita un conjunto de puntos para recorrer la menor distancia y volver al inicio.", "Ruta de un repartidor, recorrido de un técnico de servicio o de un camión recolector."],
       ["Ruteo de vehículos (VRP)", "Qué clientes atiende cada vehículo y en qué orden, sin exceder su capacidad.", "Distribución de garrafones, paquetería o medicamentos con varias camionetas."],
       ["Mochila (knapsack)", "Qué objetos elegir para maximizar su valor sin rebasar un peso o presupuesto.", "Seleccionar proyectos con un presupuesto fijo o cargar mercancía en un espacio limitado."],
       ["Asignación de horarios (timetabling)", "En qué hora y salón se imparte cada clase sin choques.", "Horarios escolares, turnos de enfermería o calendario de exámenes."],
       ["Asignación de tareas", "Qué persona o máquina realiza cada tarea para minimizar tiempo o costo.", "Repartir pedidos entre cocineros o tareas entre los integrantes de un equipo."]],
      [2100, 3300, 3438],
      "Fuente: elaboración propia con base en Korte y Vygen (2018), Toth y Vigo (2014) y Sánchez-Partida et al. (2016).")
P("El problema del agente viajero (TSP, por sus siglas en inglés) es el ejemplo más estudiado. Pérez Rave y Jaramillo Álvarez (2013) lo describen como un banco de pruebas para casi todos los métodos de solución, porque su planteamiento es sencillo y su dificultad crece muy rápido con el número de ciudades.")

# ------------------------------------------------------------------ 2
H1("2. La complejidad computacional")
H2("2.1 Qué significa")
P("La complejidad computacional estudia cuántos recursos, sobre todo tiempo y memoria, necesita un algoritmo para resolver un problema en función del tamaño de los datos de entrada, que se representa con la letra n (Cormen et al., 2022). En lugar de medir segundos, que dependen de la computadora, se cuenta cuántas operaciones básicas realiza el algoritmo y se expresa con la notación O grande. Si se duplica el tamaño de la entrada, un algoritmo O(n²) tarda unas cuatro veces más, mientras que un algoritmo O(2ⁿ) tarda el doble con cada dato que se agrega.")
P("Con esta medida los problemas se agrupan en clases. Las más importantes para la optimización combinatoria se presentan en la Tabla 2.")
TABLA("Clases de complejidad más usadas en optimización combinatoria.",
      [["Clase", "Significado", "Ejemplos"],
       ["P", "Problemas que se resuelven en tiempo polinomial, es decir, con un número de pasos que crece como una potencia de n.", "Ruta más corta entre dos puntos, árbol de expansión mínima, ordenar una lista."],
       ["NP", "Problemas cuya solución, si alguien la propone, se puede verificar en tiempo polinomial.", "Comprobar que una ruta dada mide menos de 50 km."],
       ["NP-completo", "Los problemas más difíciles de NP. Si uno de ellos se resolviera en tiempo polinomial, todos los de NP también (Cook, 1971; Karp, 1972).", "Versión de decisión del TSP, mochila, coloreo de grafos."],
       ["NP-duro", "Problemas al menos tan difíciles como los NP-completos. Incluye las versiones de optimización.", "Encontrar la ruta más corta del TSP o del VRP, horarios escolares."]],
      [1500, 4400, 2938],
      "Fuente: elaboración propia con base en Garey y Johnson (1979) y Cormen et al. (2022).")
H2("2.2 Por qué es importante al resolver problemas de optimización")
P("La mayoría de los problemas combinatorios que aparecen en la práctica son NP-duros. Hasta hoy no se conoce ningún algoritmo que los resuelva de forma exacta en tiempo polinomial, y se cree que no existe (Garey y Johnson, 1979). La consecuencia práctica se ve en la Figura 1. Si un repartidor tiene que visitar n domicilios, el número de órdenes posibles es n! (n factorial). Con 12 domicilios hay 479 001 600 órdenes; con 20 hay alrededor de 2.4 × 10¹⁸. Aunque una computadora revisara mil millones de rutas por segundo, con 20 domicilios tardaría unos 77 años en revisarlas todas.")
FIGURA("f1_crecimiento.png", 5.6,
       "Crecimiento del número de operaciones según el tamaño del problema.",
       "Fuente: elaboración propia.")
P("Por eso la complejidad computacional define la estrategia de solución. Si el problema pertenece a P o es pequeño, conviene un método exacto, como la programación entera o la enumeración, que garantiza el óptimo. Si es NP-duro y de tamaño real, se recurre a métodos **aproximados**, que entregan una solución muy buena en poco tiempo, aunque sin garantía de que sea la mejor (Melián et al., 2003). Estos métodos son las heurísticas y las metaheurísticas que se describen en las siguientes secciones.")

# ------------------------------------------------------------------ 3
H1("3. Heurísticas constructivas")
H2("3.1 Qué son")
P("Una heurística es un procedimiento basado en la intuición o en la experiencia que encuentra una buena solución en poco tiempo, sin garantizar que sea la óptima (Martí, 2003). Las heurísticas **constructivas** arman la solución desde cero, agregando un elemento a la vez. En cada paso eligen el elemento que parece mejor en ese momento, según una regla sencilla, y no regresan a cambiar las decisiones ya tomadas. Por eso también se les llama métodos voraces o *greedy*.")
P("Sus ventajas son la rapidez y la facilidad de programarlas. Su desventaja es que una decisión que parecía buena al principio puede obligar a tomar malas decisiones al final. Por ello su resultado se suele usar como punto de partida de otros métodos.")
H2("3.2 Ejemplo: el vecino más cercano en una ruta de reparto")
P("La heurística del vecino más cercano construye una ruta así (Rosenkrantz et al., 1977):")
L([
    "Iniciar en el almacén.",
    "Ir al cliente no visitado que esté más cerca de la posición actual.",
    "Repetir el paso anterior hasta visitar a todos los clientes.",
    "Regresar al almacén.",
], numbered=True)
P("La Figura 2 muestra el resultado en un caso con 12 clientes. Los números indican el orden en que la heurística los fue agregando. Para construir la ruta solo se hicieron 78 comparaciones de distancias, frente a los 479 millones de órdenes posibles. Otra heurística constructiva muy usada en el reparto con varios vehículos es el método de los ahorros de Clarke y Wright (1964), que parte de una ruta por cliente y las va uniendo cuando la unión ahorra distancia.")
FIGURA("f2_vecino.png", 2.9,
       "Ruta construida con la heurística del vecino más cercano (datos ilustrativos).",
       "Fuente: elaboración propia.")

# ------------------------------------------------------------------ 4
H1("4. Búsqueda local")
H2("4.1 En qué consiste")
P("La búsqueda local es una técnica de **mejora**: parte de una solución completa, por ejemplo la que entregó una heurística constructiva, y la modifica poco a poco mientras encuentre cambios que la mejoren (Aarts y Lenstra, 1997). Utiliza tres elementos:")
L([
    "**Solución actual:** la solución que se tiene en cada momento.",
    "**Vecindario:** el conjunto de soluciones que se obtienen al aplicar un cambio pequeño a la solución actual, como intercambiar dos clientes de lugar o invertir un tramo de la ruta.",
    "**Criterio de aceptación:** se pasa a una solución vecina solo si es mejor que la actual.",
])
P("El proceso se repite hasta que ningún vecino mejora la solución. Ese punto se llama **óptimo local**: es la mejor solución dentro de su vecindario, pero puede no ser la mejor de todas, que es el óptimo global (Hoos y Stützle, 2004).")
H2("4.2 Ejemplo sencillo: el movimiento 2-opt")
P("En los problemas de rutas, el vecindario más usado es 2-opt, propuesto por Croes (1958). El movimiento quita dos tramos de la ruta y vuelve a conectar los extremos de la otra forma posible, lo que equivale a recorrer al revés el pedazo intermedio. Si la nueva ruta es más corta, se conserva. En el plano, cada vez que dos tramos se cruzan, un movimiento 2-opt elimina el cruce y acorta la ruta.")
P("La Figura 3 muestra el efecto. A la izquierda está la ruta que resulta de visitar a los clientes en el orden en que llegaron los pedidos, con muchos tramos cruzados. A la derecha está la misma ruta después de aplicar 2-opt hasta que ningún cambio la mejora: los cruces desaparecen y la longitud baja de 68.3 a 34.1 km.")
FIGURA("f3_2opt.png", 6.0,
       "Ruta antes y después de la búsqueda local 2-opt (datos ilustrativos).",
       "Fuente: elaboración propia.")
H2("4.3 Limitación: los óptimos locales")
P("La búsqueda local se detiene en el primer óptimo local que encuentra, como se ilustra en la Figura 4. Si la solución inicial está lejos del óptimo global, el resultado final puede ser bastante peor que el mejor posible. Para salir de esos puntos se crearon las metaheurísticas.")
FIGURA("f4_optimos.png", 5.6,
       "Óptimo local y óptimo global en el espacio de soluciones.",
       "Fuente: elaboración propia con base en Blum y Roli (2003).")

# ------------------------------------------------------------------ 5
H1("5. Metaheurísticas")
H2("5.1 Qué son")
P("El término metaheurística fue propuesto por Glover (1986). Una metaheurística es una estrategia general que guía a heurísticas más simples, como la búsqueda local, para explorar el espacio de soluciones de forma más amplia y no quedarse atrapada en un óptimo local (Blum y Roli, 2003). Se llaman *meta* porque están por encima de un problema en particular: el mismo esquema sirve para rutas, horarios o asignación de tareas, cambiando solo la forma de representar la solución y de calcular su costo (Talbi, 2009).")
P("Las metaheurísticas comparten algunas ideas. Aceptan, de vez en cuando, soluciones peores para escapar de un óptimo local. Usan aleatoriedad o memoria para explorar zonas nuevas, lo que se conoce como diversificación. Y concentran el esfuerzo en las zonas prometedoras, lo que se conoce como intensificación (Melián et al., 2003). A cambio, no garantizan encontrar el óptimo global, aunque en la práctica suelen quedar muy cerca de él.")
H2("5.2 Recocido simulado")
P("El recocido simulado (*simulated annealing*) fue propuesto por Kirkpatrick et al. (1983) y se inspira en el recocido de los metales: el metal se calienta y luego se enfría despacio para que sus átomos se acomoden en una estructura estable. En el algoritmo, una variable llamada temperatura T controla qué tan dispuesto está a aceptar soluciones peores.")
L([
    "Se genera una solución vecina al azar y se calcula la diferencia de costo Δ.",
    "Si Δ es negativa, es decir, si el vecino es mejor, se acepta siempre.",
    "Si el vecino es peor, se acepta con probabilidad e^(−Δ/T). Con temperatura alta se aceptan muchos empeoramientos; con temperatura baja casi ninguno.",
    "La temperatura se reduce poco a poco, por ejemplo multiplicándola por 0.95, hasta que el algoritmo se estabiliza.",
], numbered=True)
P("Al principio el algoritmo explora con libertad y al final se comporta como una búsqueda local. Sánchez-Partida et al. (2016) lo usaron para construir los horarios de una universidad mexicana y asignaron 9 620 sesiones de clase sin choques.")
H2("5.3 Algoritmos genéticos")
P("Los algoritmos genéticos fueron desarrollados por Holland (1975) y difundidos por Goldberg (1989). Imitan la evolución natural: trabajan con una **población** de soluciones llamadas individuos, en lugar de una sola. En cada generación se seleccionan los mejores individuos según su aptitud (por ejemplo, las rutas más cortas), se cruzan para combinar partes de dos soluciones y se aplican mutaciones, pequeños cambios al azar que mantienen la variedad. Después de muchas generaciones, la población se concentra en soluciones de buena calidad.")
H2("5.4 Búsqueda tabú")
P("La búsqueda tabú fue introducida por Glover (1986) y desarrollada por Glover y Laguna (1997). En cada iteración se mueve al mejor vecino aunque sea peor que la solución actual, y guarda en una **lista tabú** los movimientos recientes para no deshacerlos durante algunas iteraciones. Esa memoria evita que la búsqueda regrese al óptimo local del que acaba de salir. Un criterio de aspiración permite romper la prohibición cuando un movimiento tabú produce la mejor solución encontrada hasta ese momento.")
TABLA("Comparación de las tres metaheurísticas descritas.",
      [["Característica", "Recocido simulado", "Algoritmo genético", "Búsqueda tabú"],
       ["Inspiración", "Enfriamiento lento de un metal", "Evolución y selección natural", "Memoria humana"],
       ["Soluciones por iteración", "Una", "Una población", "Una"],
       ["Cómo escapa de un óptimo local", "Acepta empeoramientos con una probabilidad que baja con la temperatura", "Cruce y mutación generan individuos en zonas nuevas", "Se mueve al mejor vecino aunque empeore y prohíbe regresar"],
       ["Parámetros principales", "Temperatura inicial y factor de enfriamiento", "Tamaño de población, probabilidad de cruce y de mutación", "Tamaño de la lista tabú y número de iteraciones"],
       ["Uso típico", "Horarios, rutas, diseño de circuitos", "Diseño, planeación, rutas", "Ruteo de vehículos, asignación, programación de la producción"]],
      [2000, 2280, 2280, 2278],
      "Fuente: elaboración propia con base en Kirkpatrick et al. (1983), Goldberg (1989), Glover y Laguna (1997) y Talbi (2009).")

# ------------------------------------------------------------------ 6
H1("6. Ejemplo práctico: rutas de reparto de una purificadora de agua")
H2("6.1 Descripción del problema")
P("Una purificadora de agua de una colonia de Monterrey entrega garrafones a domicilio con una sola camioneta. Cada mañana recibe en promedio 12 pedidos por WhatsApp y el repartidor los atiende en el orden en que llegaron. Ese orden lo hace cruzar la colonia varias veces, gastar más gasolina y llegar tarde con los últimos clientes. El dueño quiere saber en qué orden visitar los domicilios para recorrer la menor distancia posible, salir de la purificadora y regresar a ella.")
P("Se trata de un problema del agente viajero: con 12 domicilios hay 12! = 479 001 600 órdenes posibles, y el número cambia cada día porque los pedidos son distintos. La Figura 5 representa un día típico, con la purificadora (almacén) y los domicilios C1 a C12.")
FIGURA("f5_escenario.png", 2.9,
       "Ubicación de la purificadora y de los 12 domicilios de un día típico (datos ilustrativos).",
       "Fuente: elaboración propia.")
H2("6.2 Planteamiento como problema de optimización combinatoria")
TABLA("Elementos del problema de reparto.",
      [["Elemento", "En el problema de la purificadora"],
       ["Variables de decisión", "El orden en que la camioneta visita los 12 domicilios."],
       ["Función objetivo", "Minimizar la distancia total recorrida (o el tiempo), desde que sale de la purificadora hasta que regresa."],
       ["Restricciones", "Visitar cada domicilio exactamente una vez; iniciar y terminar en la purificadora. Si se agregan más camionetas, no rebasar la carga de garrafones de cada una."],
       ["Espacio de soluciones", "Todas las permutaciones de los 12 domicilios: 479 001 600 rutas."],
       ["Datos necesarios", "La distancia o el tiempo entre cada par de puntos, que se puede obtener de un mapa digital."]],
      [2600, 6238],
      "Fuente: elaboración propia.")
H2("6.3 Cómo se aplicarían las técnicas estudiadas")
P("Revisar todas las rutas no es práctico, y además el plan se necesita cada mañana en pocos minutos. Por eso se propone combinar las tres técnicas en etapas, como recomiendan Rocha Medina et al. (2011) para los problemas de ruteo:")
L([
    "**Heurística constructiva.** Con el método del vecino más cercano se obtiene en segundos una primera ruta razonable, como la de la Figura 2. Esta ruta ya evita los recorridos de ida y vuelta que produce atender los pedidos en el orden en que llegan.",
    "**Búsqueda local.** Sobre esa ruta se aplican movimientos 2-opt hasta eliminar todos los cruces (Figura 3). Cada movimiento solo requiere comparar la longitud de cuatro tramos, así que la mejora es inmediata.",
    "**Metaheurística.** Para no quedarse en el primer óptimo local, se aplica recocido simulado. La ruta del paso anterior es la solución inicial; en cada iteración se genera una ruta vecina con un movimiento 2-opt o con el intercambio de dos domicilios, y se acepta según la regla de la temperatura. El procedimiento se resume en la Figura 6. Al terminar, se entrega al repartidor la mejor ruta encontrada.",
], numbered=True)
FIGURA("f6_flujo_rs.png", 3.5,
       "Diagrama de flujo del recocido simulado aplicado a la ruta de reparto.",
       "Fuente: elaboración propia con base en Kirkpatrick et al. (1983).")
P("Esta propuesta se puede llevar a una hoja de cálculo o a un programa corto, y el repartidor solo tendría que capturar los domicilios del día. Si la purificadora crece y usa dos o más camionetas, el problema se convierte en un problema de ruteo de vehículos con capacidad. En ese caso se puede empezar con el método de los ahorros de Clarke y Wright (1964) y mejorar con búsqueda tabú, que es una de las metaheurísticas con mejores resultados en este tipo de problemas (Toth y Vigo, 2014). Salazar Hornig y Ruiz Fuentealba (2009) aplicaron un enfoque parecido, con colonias de hormigas, a la recolección de residuos en contenedores, que tiene la misma estructura.")
P("Con la ruta optimizada, la purificadora reduciría los kilómetros recorridos y, con ello, el gasto de gasolina y el tiempo de entrega. También podría prometer horarios de entrega más precisos a sus clientes.")

# ------------------------------------------------------------------ Conclusiones
H1("Conclusiones")
P("La optimización combinatoria busca la mejor combinación dentro de un conjunto finito de opciones. Aparece en tareas cotidianas como repartir pedidos, armar horarios o distribuir trabajo. Plantear el problema suele ser sencillo; lo difícil es el tamaño del espacio de soluciones, porque con apenas 20 clientes revisar todas las rutas tomaría décadas. La complejidad computacional explica este fenómeno y ayuda a decidir cuándo conviene un método exacto y cuándo uno aproximado.")
P("Las técnicas estudiadas se complementan. Las heurísticas constructivas dan una primera solución en segundos; la búsqueda local la mejora hasta un óptimo local; y las metaheurísticas, como el recocido simulado, los algoritmos genéticos y la búsqueda tabú, permiten salir de ese óptimo para acercarse al mejor resultado posible. En el caso de la purificadora, combinar el vecino más cercano, 2-opt y el recocido simulado permite obtener cada mañana una ruta corta sin necesidad de revisar los 479 millones de órdenes posibles.")
P("Como aprendizaje personal, este trabajo mostró que muchos problemas que se resuelven a ojo en la vida diaria tienen una estructura matemática conocida, y que reconocerla permite usar métodos probados para tomar mejores decisiones.")

# ------------------------------------------------------------------ Referencias
H1("Referencias")
for r in [
    "Aarts, E. H. L., & Lenstra, J. K. (Eds.). (1997). *Local search in combinatorial optimization*. John Wiley & Sons.",
    "Blum, C., & Roli, A. (2003). Metaheuristics in combinatorial optimization: Overview and conceptual comparison. *ACM Computing Surveys, 35*(3), 268–308. https://doi.org/10.1145/937503.937505",
    "Clarke, G., & Wright, J. W. (1964). Scheduling of vehicles from a central depot to a number of delivery points. *Operations Research, 12*(4), 568–581. https://doi.org/10.1287/opre.12.4.568",
    "Cook, S. A. (1971). The complexity of theorem-proving procedures. En *Proceedings of the Third Annual ACM Symposium on Theory of Computing* (pp. 151–158). ACM. https://doi.org/10.1145/800157.805047",
    "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4.ª ed.). MIT Press.",
    "Croes, G. A. (1958). A method for solving traveling-salesman problems. *Operations Research, 6*(6), 791–812. https://doi.org/10.1287/opre.6.6.791",
    "Garey, M. R., & Johnson, D. S. (1979). *Computers and intractability: A guide to the theory of NP-completeness*. W. H. Freeman.",
    "Glover, F. (1986). Future paths for integer programming and links to artificial intelligence. *Computers & Operations Research, 13*(5), 533–549. https://doi.org/10.1016/0305-0548(86)90048-1",
    "Glover, F., & Laguna, M. (1997). *Tabu search*. Kluwer Academic Publishers.",
    "Goldberg, D. E. (1989). *Genetic algorithms in search, optimization, and machine learning*. Addison-Wesley.",
    "Hillier, F. S., & Lieberman, G. J. (2015). *Introducción a la investigación de operaciones* (10.ª ed.). McGraw-Hill.",
    "Holland, J. H. (1975). *Adaptation in natural and artificial systems*. University of Michigan Press.",
    "Hoos, H. H., & Stützle, T. (2004). *Stochastic local search: Foundations and applications*. Morgan Kaufmann.",
    "Karp, R. M. (1972). Reducibility among combinatorial problems. En R. E. Miller & J. W. Thatcher (Eds.), *Complexity of computer computations* (pp. 85–103). Plenum Press.",
    "Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. *Science, 220*(4598), 671–680. https://doi.org/10.1126/science.220.4598.671",
    "Korte, B., & Vygen, J. (2018). *Combinatorial optimization: Theory and algorithms* (6.ª ed.). Springer.",
    "Martí, R. (2003). Procedimientos metaheurísticos en optimización combinatoria. *Matemàtiques, 1*(1), 3–62. Universitat de València.",
    "Melián, B., Moreno Pérez, J. A., & Moreno Vega, J. M. (2003). Metaheurísticas: una visión global. *Inteligencia Artificial. Revista Iberoamericana de Inteligencia Artificial, 7*(19), 7–28.",
    "Papadimitriou, C. H., & Steiglitz, K. (1998). *Combinatorial optimization: Algorithms and complexity*. Dover.",
    "Pérez Rave, J. I., & Jaramillo Álvarez, G. P. (2013). Espacio literario relevante sobre el problema del vendedor viajero (TSP): contenido, clasificación, métodos y campos de inspiración. *Production, 23*(4). https://doi.org/10.1590/S0103-65132013005000003",
    "Rocha Medina, L. B., González La Rotta, E. C., & Orjuela Castro, J. A. (2011). Una revisión al estado del arte del problema de ruteo de vehículos: evolución histórica y métodos de solución. *Ingeniería, 16*(2), 35–55. Universidad Distrital Francisco José de Caldas.",
    "Rosenkrantz, D. J., Stearns, R. E., & Lewis, P. M. (1977). An analysis of several heuristics for the traveling salesman problem. *SIAM Journal on Computing, 6*(3), 563–581. https://doi.org/10.1137/0206041",
    "Salazar Hornig, E., & Ruiz Fuentealba, N. (2009). Modelo ACO para la recolección de residuos por contenedores. *Ingeniare. Revista chilena de ingeniería, 17*(2), 236–243.",
    "Sánchez-Partida, D., Baquela, E. G., Mora-Vargas, J., & Smith, N. R. (2016). Estudio de caso: Recocido simulado para mejorar el calendario educativo. *Nova Scientia, 8*(17), 340–360. https://www.scielo.org.mx/scielo.php?pid=S2007-07052016000200340&script=sci_abstract",
    "Talbi, E.-G. (2009). *Metaheuristics: From design to implementation*. John Wiley & Sons.",
    "Toth, P., & Vigo, D. (Eds.). (2014). *Vehicle routing: Problems, methods, and applications* (2.ª ed.). SIAM.",
]:
    REF(r)
