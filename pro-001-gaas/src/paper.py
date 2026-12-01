"""Technical (paper-format) version -> reports/latex/paper.tex."""
from __future__ import annotations

import re

from common import ROOT
from numbers_doc import collect, fill

TEMPLATE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[spanish,es-noshorthands]{babel}
\usepackage{amsmath}
\usepackage{prometeo}
\usepackage{booktabs,float,microtype,array,longtable}
\usepackage[a4paper,margin=2.5cm,headheight=14pt]{geometry}
\usepackage[hidelinks]{hyperref}\usepackage{xurl}
\setlist{itemsep=2pt,topsep=4pt}
\renewcommand{\arraystretch}{1.12}
\setdoc{El mercado de los\\ juegos como servicio}{Exceso de entrada en un mercado de atención concentrada. Evidencia de Steam, 2012--2026}{}{Versión larga · paper técnico}{30 de noviembre de 2026}{}
\begin{document}
\prometeocover

\begin{abstract}
\noindent Los juegos como servicio (\emph{games as a service}, GaaS), que se actualizan durante años y se financian con compras posteriores a la venta, son el centro del negocio de las grandes editoras. La mayoría de los que se lanzan, sin embargo, fracasa, y aun así la entrada no deja de crecer. Este trabajo estudia esa aparente contradicción con una base construida a partir de datos públicos de Steam, que sigue la actividad mensual de <<NAPPS>> juegos entre 2012 y 2026 e incluye una muestra ponderada de los lanzamientos de 2018 a 2025, también de los que nunca tuvieron jugadores. La atención dedicada a estos juegos se duplicó en el período, pero quedó en manos de los mismos títulos de hace casi una década, y buena parte de lo que gana un lanzamiento exitoso lo pierden otros juegos. La cantidad de lanzamientos también se duplicó, sin que mejorara la probabilidad de éxito de cada uno, ya que apenas el <<LALIVE>> conserva mil jugadores al cabo de un año. Un concurso de Tullock en el que los entrantes compiten contra juegos ya establecidos, calibrado con estos datos, reproduce el patrón. Llegar a los primeros puestos vale varios años de ingresos y a cada editora le conviene intentarlo, pero el conjunto de los entrantes gasta casi todo el valor en disputa y el beneficio esperado de cada uno queda cerca de cero. La paradoja se entiende entonces como un caso de exceso de entrada.
\end{abstract}

\section{Introducción}
En el año fiscal 2025, Electronic Arts obtuvo \$5.461 millones de sus \$7.463 millones de ingresos de los servicios en vivo~\cite{ea}, y Take-Two atribuyó el 80\,\% de sus reservas netas al gasto recurrente de los jugadores~\cite{tt}. Para las grandes editoras, el modelo dominante dejó de ser el juego que se vende una vez y pasó a ser el que se mantiene activo durante años y se financia con compras posteriores. Esa apuesta tiene, sin embargo, un costo de fracaso muy alto. En 2024 Warner Bros. registró un deterioro de \$200 millones por \emph{Suicide Squad: Kill the Justice League}~\cite{wb}, y Sony cerró \emph{Concord} semanas después de su lanzamiento, junto con el estudio que lo había desarrollado, con pérdidas que la prensa estimó entre \$200 y \$400 millones~\cite{vgc}. Ninguno de los dos casos frenó la entrada. En Steam se lanzaron en 2025 unos <<LAUNCH25>> juegos con modelo de servicio, casi el doble que en 2018.

La respuesta intuitiva es que el premio justifica el riesgo. Pero un premio grande explica la entrada solo si la probabilidad de obtenerlo no es despreciable y si cada lanzamiento atrae jugadores que antes no estaban. Si la atención total crece poco y la siguen concentrando los mismos títulos, lo que gana un entrante sale en buena medida de otros juegos, y la cuenta de cada editora cambia. Este trabajo mide esas tres magnitudes, el tamaño del premio, la probabilidad de alcanzarlo y la parte del éxito de uno que es pérdida de otros, y las combina en un modelo de la decisión de entrar.

Los datos muestran que la atención dedicada a los juegos como servicio se duplicó entre 2018 y 2026, aunque el resto de Steam creció todavía más rápido. Dentro del segmento esa atención sigue concentrada en títulos lanzados antes de 2018, y el juego que ocupa el primer lugar lo conserva un año después en el <<PERS1>> de los casos, frente al <<PERS1N>> en el resto de la plataforma. La cantidad de lanzamientos casi se duplicó en el mismo período, mientras la proporción que alcanza una audiencia mínima se mantuvo estable. Y cuando un lanzamiento grande tiene éxito, el resto de Steam pierde en los tres meses siguientes unos <<SUB>> jugadores por cada 100 que suma el juego nuevo, de modo que la expansión neta del mercado es pequeña.

Para interpretar estos resultados usamos un concurso de Tullock~\cite{tullock} en el que los entrantes disputan la atención del segmento a un grupo de juegos establecidos que parte con ventaja. Calibrado con la participación de esos juegos y con el número de lanzamientos grandes por año, el modelo deja a cada entrante un beneficio esperado cercano a cero, aunque llegar a los primeros puestos valga varios años de ingresos. Luego lo extendemos a un juego repetido, en el que el premio es desplazar al líder y conservar su lugar, y en el que el líder puede invertir para defenderse. El resultado es un caso de exceso de entrada en el sentido de Mankiw y Whinston~\cite{mw}. Cada editora pesa los ingresos que obtendría si llega, pero no los que pierden las demás, y la suma de decisiones individualmente razonables disipa casi toda la renta disputada.

El trabajo se apoya en varias literaturas. Rosen~\cite{rosen} mostró que, cuando consumir requiere tiempo y atención, pequeñas diferencias de calidad se traducen en grandes diferencias de demanda, lo que ayuda a entender la concentración en pocos títulos. La persistencia de los líderes es coherente con las externalidades de red~\cite{ks} y con los costos de cambio~\cite{klemperer}. La teoría de concursos~\cite{tullock,konrad} y el análisis del exceso de entrada~\cite{mw} dan el marco del modelo, y los trabajos sobre inversión para disuadir la entrada~\cite{dixit80,gn} permiten estudiar la reacción de los líderes. Nuestra contribución es medir estas fuerzas en un mercado digital grande, con una base que incluye los lanzamientos que fracasaron en lugar de observar solo a los que tuvieron éxito.

La Sección~\ref{sec:datos} describe los datos y la Sección~\ref{sec:hechos} presenta la evidencia descriptiva. La Sección~\ref{sec:modelo} desarrolla y calibra el modelo, la Sección~\ref{sec:mecanismos} contrasta sus mecanismos y la Sección~\ref{sec:robustez} reúne las pruebas de robustez. La Sección~\ref{sec:conclusion} concluye.

\section{Datos}\label{sec:datos}
\subsection{Fuentes}
La fuente principal es SteamCharts, que publica el promedio y el pico mensual de jugadores simultáneos de cada juego de Steam desde julio de 2012. El catálogo de <<FRAMEN>> juegos proviene del buscador de la tienda de Steam. Las características de cada juego, como sus categorías, géneros y desarrolladores, provienen de un volcado público de la tienda, y la frecuencia de sus actualizaciones, de la API oficial de noticias de Steam. Los datos llegan hasta octubre de 2026, y el Apéndice~\ref{app:datos} detalla cada fuente y sus límites.

\subsection{Medida de actividad}
Medimos la actividad de cada juego con su promedio mensual de jugadores simultáneos, $q_{it}$. Como una persona juega a un solo juego a la vez, la suma entre juegos aproxima la cantidad de personas en partida en Steam en un momento dado. No es una medida de usuarios únicos, de ventas ni de ingresos. La participación del juego $i$ en el mes $t$ es $s_{it}=q_{it}/\sum_j q_{jt}$, y la concentración se mide con el índice de Herfindahl--Hirschman, $HHI_t=10\,000\sum_i s_{it}^2$.

\subsection{Clasificación de los juegos como servicio}
Consideramos juego como servicio a un juego online persistente que recibe contenido de forma continua y se monetiza después de la compra, porque es gratuito, porque vende pases de batalla o microtransacciones o porque publica expansiones periódicas. Los juegos con más jugadores se clasificaron a mano en dos grupos. El núcleo (<<NA>> juegos, como Counter-Strike~2, Dota~2 o Apex Legends) reúne los juegos en los que el servicio es el producto, y el grupo extendido (<<NB>>) los casos más débiles o híbridos, como los deportes anuales con modos en vivo. El resto se clasifica con una regla que considera LS a los juegos online gratuitos o MMO (<<NP>> juegos). Los juegos \emph{idle}, que corren en segundo plano, no se consideran LS.

Como la lista manual se armó mirando los juegos más jugados, podría inclinar los resultados hacia los casos exitosos. Por eso repetimos todos los resultados principales con una clasificación algorítmica que usa solo información disponible al momento del lanzamiento y aplica la misma regla a todos los juegos (Apéndice~\ref{app:clasif}). Frente a la lista manual, esa clasificación tiene una precisión de <<PREC>> y una cobertura de <<REC>>.

\subsection{Muestra}
Trabajamos con dos muestras que responden a preguntas distintas. Para medir la cantidad total de jugadores descargamos el historial de todos los juegos con al menos 500 reseñas y de los lanzados en 2018--2025 con al menos 200. Son <<NAPPS>> juegos con datos, que cubren alrededor del 96\,\% de los jugadores. Esa muestra deja afuera a la mayoría de los lanzamientos que fracasaron, de modo que no sirve para medir la probabilidad de éxito. Para eso tomamos una muestra aleatoria de todos los lanzamientos de 2018 a 2025, estratificada por número de reseñas, que incluye la cola larga y los juegos ya retirados de la tienda. Son <<NSAMPLED>> juegos que representan unos <<POPEST>> mil lanzamientos, y cada uno se pondera por la inversa de su probabilidad de selección~\cite{ht}. Un juego sin historial de jugadores cuenta como un lanzamiento sin audiencia, situación en la que está el <<NORECORD>> de los lanzamientos.

La fecha de lanzamiento requiere un cuidado especial. La tienda muestra la fecha de la versión 1.0 y no la del acceso anticipado, y por eso Palworld figura en 2026 aunque superó el millón de jugadores en enero de 2024. Tomamos como fecha de lanzamiento la más temprana entre la tienda, el volcado y el primer mes con actividad real, lo que corrige la fecha de <<NREDATED>> juegos.

\section{Evidencia descriptiva}\label{sec:hechos}
Esta sección documenta cinco regularidades de los datos. Las cuatro primeras se refieren a los juegos grandes y son las que el modelo de la Sección~\ref{sec:modelo} busca explicar. La quinta describe lo que ocurre en los nichos.

\subsection{Tamaño y concentración de la atención}\label{sec:masa}
La Figura~\ref{fig:masa} muestra la evolución de los jugadores simultáneos promedio en cada grupo de juegos. En octubre de 2026 había en promedio <<LS26>> millones de jugadores en juegos LS, <<LSMULT>> veces los <<LS18>> millones de octubre de 2018. El resto de Steam creció más rápido, de <<NON18>> a <<NON26>> millones, y por eso la participación de los juegos LS bajó de <<SH18>> a <<SH26>>. El crecimiento vino acompañado de una menor concentración en toda la plataforma. Los cinco juegos más jugados de Steam pasaron de reunir el <<T5_18>> de la actividad a reunir el <<T5_26>>, y el HHI bajó de <<HHI18>> a <<HHI26>> (Tabla~\ref{tab:oct}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig1.png}\caption{Jugadores simultáneos promedio por grupo, en millones. El núcleo LS agrupa los juegos en los que el servicio es el producto, y el grupo LS extendido, los de servicio más débil o híbrido junto con los clasificados por la regla automática.}\label{fig:masa}\end{figure}
\begin{table}[H]\centering\small\begin{tabular}{@{}rrrrrrr@{}}\toprule
Octubre & Total (M) & LS (M) & Part. LS & Juegos LS $\geq$1.000 & Top 5 Steam & HHI \\\midrule
<<TAB_OCT>>\bottomrule\end{tabular}
\caption{Jugadores simultáneos promedio en octubre de cada año.}\label{tab:oct}\end{table}

\subsection{Persistencia de los líderes}\label{sec:conc}
Dentro del segmento LS, en cambio, la atención sigue concentrada en juegos viejos. La Figura~\ref{fig:vint} reparte a los jugadores LS de cada mes según el año en que se lanzó originalmente el juego al que juegan. En 2026, el <<PRE>> juega a títulos lanzados antes de 2018 y solo el <<NEW22>> a títulos lanzados desde 2022.

Los primeros puestos también cambian poco. Para medirlo calculamos, mes a mes, la probabilidad de que un juego que está en el top $k$ siga allí doce meses después. La Figura~\ref{fig:trono} muestra que en los juegos LS el primero conserva su lugar el <<PERS1>> de las veces y los del top 3 el <<PERS3>>, frente al <<PERS1N>> y el <<PERS3N>> en el resto de Steam. Más abajo hay más recambio. <<NDETH>> juegos lanzados desde 2018 ocuparon un lugar del top 10 LS durante al menos seis meses (<<DETH>>), y en 2026 tienen el <<NEWTOP10_26>> de esos lugares. Los tres primeros puestos, sin embargo, siguen ocupados por juegos anteriores a 2018 (Tabla~\ref{tab:top}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig3.png}\caption{Jugadores LS según el año de lanzamiento original del juego. Counter-Strike~2 conserva la fecha de CS:GO, 2012.}\label{fig:vint}\end{figure}
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig18.png}\caption{Probabilidad de que un juego que está en el top 1, 3, 5 o 10 siga en ese grupo doce meses después, promedio 2013--2026.}\label{fig:trono}\end{figure}
\begin{table}[H]\centering\scriptsize
\begin{tabular}{@{}r>{\raggedright\arraybackslash}p{3.6cm}r>{\raggedright\arraybackslash}p{3.6cm}r@{}}\toprule
 & \multicolumn{2}{c}{2018} & \multicolumn{2}{c}{2026 (enero--octubre)}\\\cmidrule(lr){2-3}\cmidrule(lr){4-5}
 & Juego & Miles & Juego & Miles \\\midrule
<<TAB_TOP>>\bottomrule\end{tabular}
\caption{Los diez juegos LS con más jugadores simultáneos promedio, en miles.}\label{tab:top}\end{table}

\subsection{Entrada y supervivencia}\label{sec:entrada}
La Figura~\ref{fig:entrada} muestra la cantidad estimada de lanzamientos LS por año y cuántos de ellos alcanzan 1.000 jugadores promedio en sus tres primeros meses. Los lanzamientos pasaron de unos <<LAUNCH18>> en 2018 a <<LAUNCH25>> en 2025, con un máximo de <<LAUNCHMAX>> en <<LAUNCHMAXY>>. Los que superan el umbral pasaron de <<SUCC18>> a <<SUCC25>> por año, de modo que la tasa de éxito se mantuvo entre el <<RATE18>> y el <<RATE25>>. Elegimos el umbral de 1.000 jugadores porque separa aproximadamente al 1\,\% superior de todos los lanzamientos (el percentil 99 de la base es de <<P99>> jugadores), y la Sección~\ref{sec:robustez} muestra que los resultados no dependen de esa elección.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig8.png}\caption{Lanzamientos LS por año y cantidad que alcanza 1.000 jugadores en sus tres primeros meses, estimación ponderada.}\label{fig:entrada}\end{figure}

La Tabla~\ref{tab:reach} compara a los lanzamientos LS con los demás juegos online y con el resto. Un juego LS tiene la misma probabilidad de lograr tracción que otro juego online (<<LREACH>> frente a <<OREACH>>), pero la conserva mejor. Al cabo de un año sigue con 1.000 jugadores el <<LALIVE>> de los LS y el <<OALIVE>> de los online no LS. La diferencia aparece también entre los que lograron tracción. La Figura~\ref{fig:km} muestra, para ellos, la proporción que se mantiene por encima del 20\,\% de su audiencia inicial a medida que pasan los meses, estimada con un Kaplan--Meier ponderado~\cite{km}. Después de un año sigue por encima de ese nivel el <<KMLS>> de los LS, frente al <<KMO>> de los online no LS. Si además controlamos por el tamaño del lanzamiento, el tipo de juego, el precio y el año, un modelo de riesgos proporcionales~\cite{cox} estima para los LS un riesgo de caída entre <<COXRED_LO>> y <<COXRED_HI>> menor.
\begin{table}[H]\centering\small\begin{tabular}{@{}lrcc@{}}\toprule
Grupo & Lanzamientos & Llega a 1.000 [IC 95\,\%] & Sigue con 1.000 al año [IC 95\,\%] \\\midrule
<<TAB_REACH>>\bottomrule\end{tabular}
\caption{Lanzamientos 2018--2025, estimación ponderada con intervalos \emph{bootstrap} estratificados.}\label{tab:reach}\end{table}
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig6.png}\caption{Proporción de los lanzamientos con tracción que sigue por encima del 20\,\% de su audiencia inicial, según los meses transcurridos desde el lanzamiento (Kaplan--Meier ponderado).}\label{fig:km}\end{figure}

\subsection{Sustitución entre juegos}\label{sec:eventos}
Si los lanzamientos atrajeran sobre todo jugadores nuevos, la entrada sería menos paradójica, porque el éxito de uno no reduciría la audiencia de los demás. Para medir cuánto de lo que gana un juego nuevo es pérdida de otros, tratamos como eventos los <<NEV>> lanzamientos de 2019 a 2025 que superaron los 15.000 jugadores promedio en sus tres primeros meses (<<NEV_LS>> LS y <<NEV_NO>> no LS). Llamamos $Q_{ek}$ a los jugadores del juego nuevo en el mes $k$ relativo al lanzamiento $e$, y $T^{ex}_{ek}$ a los del resto de Steam, ambos sin estacionalidad~\cite{stl}. Estimamos
\begin{equation}\Delta T^{ex}_{ek}=\alpha_e+\sum_{\ell=0}^{3}\gamma_\ell\,\Delta Q_{e,k-\ell}+\varepsilon_{ek},\end{equation}
con errores agrupados por evento. La suma $\sum_\ell\gamma_\ell$ mide cuánto cambia el resto de Steam por cada jugador que suma el juego nuevo. Un valor de 0 indicaría pura expansión del mercado, y uno de $-1$, pura sustitución.

La Figura~\ref{fig:agg} muestra esa respuesta acumulada a medida que pasan los meses. Por cada 100 jugadores que suma un lanzamiento grande, el resto de Steam pierde <<SUB>> en tres meses, con un intervalo de confianza del 95\,\% que va de <<SUB_LO>> a <<SUB_HI>>. El resultado se mantiene para los lanzamientos más grandes (<<SUB_BIG>>, con un intervalo de <<SUB_BIG_LO>> a <<SUB_BIG_HI>>) y al excluir secuelas y ediciones anuales (<<SUB_NOSUC>>), lo que descarta que se trate solo de jugadores que se mudan dentro de una misma franquicia (Tabla~\ref{tab:het}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig9.png}\caption{Cambio acumulado en los jugadores del resto de Steam por cada jugador que suma el juego nuevo, con intervalos de confianza del 95\,\%. Un valor de $-1$ indica sustitución completa.}\label{fig:agg}\end{figure}

Queda por saber quién pierde esos jugadores. Para los rivales directos usamos un diseño de diferencias en diferencias apilado~\cite{cengiz}. Consideramos rivales a todos los juegos activos que comparten etiquetas específicas con el entrante, ponderados por su similitud, y comparamos a cada uno con los cinco juegos no relacionados cuya trayectoria en los doce meses previos más se le parece~\cite{adh}. Con efectos fijos por evento, los rivales de un LS nuevo pierden <<RIV0>> jugadores por cada 100 del entrante en el mismo mes (error estándar <<RIV0_SE>>) y <<RIV3>> en tres meses, sobre <<RIV_NEV>> eventos con historia suficiente. Un placebo que asigna una fecha de lanzamiento falsa, doce meses antes de la real, no muestra pérdida (<<PLAC>> por cada 100, $p=<<PLAC_P>>$). La Figura~\ref{fig:match} compara la trayectoria de los rivales con la de sus controles y muestra que la pérdida no se revierte, ya que entre los meses 10 y 12 los rivales siguen un <<RIVLATE>>\,\% por debajo. Los restantes <<OTHER_SUB>> jugadores de cada 100 salen de juegos que no se parecen al entrante, lo que indica que la competencia es por el tiempo de juego en general.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig14.png}\caption{Diferencia entre los rivales de los lanzamientos LS y sus controles, emparejados por su trayectoria en los meses $-12$ a $-2$. Se muestran la fecha real y el placebo, con intervalos de confianza del 95\,\%.}\label{fig:match}\end{figure}

\subsection{Congestión por subgénero}\label{sec:congestion}
Fuera de los grandes lanzamientos, la entrada se reparte en nichos. Para cada una de las <<NTAGS>> etiquetas de Steam con muestra suficiente medimos la congestión como el número de lanzamientos por año por cada 1.000 jugadores que reúne el nicho. La Figura~\ref{fig:cong} relaciona esa congestión con la proporción de lanzamientos que sigue activa al año. Los nichos más congestionados, como las plataformas 2D o las novelas visuales, reciben decenas de lanzamientos por cada 1.000 jugadores, y en ellos casi ningún lanzamiento sobrevive. La correlación entre el logaritmo de la congestión y la supervivencia es de <<CONG_CORR>> (Apéndice~\ref{app:tablas}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig12.png}\caption{Congestión y supervivencia por etiqueta de Steam. El tamaño de cada punto es la cantidad de jugadores del nicho en 2025.}\label{fig:cong}\end{figure}

\section{Modelo}\label{sec:modelo}
La evidencia de la sección anterior sugiere que la entrada funciona como un concurso. La atención total crece poco con cada lanzamiento, los juegos establecidos parten con ventaja y cada entrante disputa una parte de un mismo total. En esta sección formalizamos esa idea con un concurso de Tullock al que agregamos un grupo de juegos establecidos, lo calibramos con los datos y lo extendemos en tres direcciones.

\subsection{Concurso de entrada}
Sea $V$ el gasto anual de los jugadores en el segmento, en tiempo o en dinero. Los juegos establecidos tienen una masa efectiva $I$, que resume su comunidad, su contenido acumulado y su reputación, y en esta versión del modelo no actúan estratégicamente. Cada uno de los $n$ entrantes invierte $x_i$ en desarrollo, contenido y marketing y obtiene la fracción $x_i/(X+I)$ del total, donde $X=\sum_j x_j$. Es el concurso de Tullock~\cite{tullock} con un participante pasivo de tamaño $I$. Cada entrante maximiza $\pi_i=V\,x_i/(X+I)-x_i$, y en el equilibrio simétrico, si llamamos $S=nx+I$ a la masa total,
\begin{equation}nS^2-V(n-1)\,S-V\,I=0,\qquad x^*=\frac{S-I}{n},\qquad \pi^*=V\frac{x^*}{S}-x^*.\end{equation}
La participación y el beneficio de cada entrante caen cuando aumentan $I$ o $n$, y si $I\geq V$ ningún entrante invierte~\cite{konrad}. A medida que crece el número de entrantes, el gasto agregado se acerca al valor disputable, $V-I$, y el beneficio esperado tiende a cero. Esta disipación de la renta es la forma que toma aquí el exceso de entrada de Mankiw y Whinston~\cite{mw}. Cada entrante incluye en su cálculo la demanda que obtiene, pero no la que pierden los demás, y por eso la libre entrada lleva a más competidores de los que convendrían al conjunto.

\subsection{Calibración}
El modelo queda determinado por dos magnitudes observables. En equilibrio, la participación de los juegos establecidos es $I/S$, y en los datos los juegos LS lanzados antes de 2018 reúnen el <<INC_SHARE>> de los jugadores del segmento. El número de entrantes $n$ corresponde a los lanzamientos LS grandes, de los que hubo <<NENT>> por año entre 2019 y 2025. Con estos valores, $I/V=<<IV>>$.

Pensemos en lo que esto implica para un año típico. Cada entrante invierte el equivalente al <<EFFORT_EACH>> de lo que los jugadores gastan en el segmento y se queda, en promedio, con el <<SHARE_EACH>>. La diferencia, el <<PROFIT_EACH>> de $V$, es todo su beneficio esperado, mientras que el gasto conjunto de los entrantes llega al <<DISSIP>> de $V$. Con la ventaja que hoy tienen los juegos establecidos, el segmento está cerca de la disipación total de la renta.

\subsection{El juego de derrocar al líder (\emph{Take-Down the King})}\label{sec:dinamica}
El concurso anterior trata el premio como el ingreso de un solo año. En un juego como servicio, sin embargo, quien llega a los primeros puestos suele conservarlos y cobra durante varios años. Para incorporar ese rasgo planteamos un juego repetido que llamamos \emph{derrocar al rey}. El rey es el juego que ocupa un lugar en la cima del ranking, y los entrantes compiten por reemplazarlo y quedarse con sus rentas futuras.

Supongamos que quien ocupa un lugar del top lo conserva de un año al siguiente con probabilidad $s$, y que las rentas futuras se descuentan con un factor $\delta$. El valor de llegar es entonces $V\cdot M$, con
\begin{equation}M=\sum_{t\geq0}(\delta s)^t=\frac{1}{1-\delta s}.\end{equation}
La probabilidad $s$ es la persistencia anual medida en la Sección~\ref{sec:conc}. Con $\delta=0{,}9$, un lugar en el top 10 LS vale $M=<<M10>>$ años de renta, y uno en el top 3, <<M3>>.

Qué ocurre con el concurso cuando el premio pasa a ser $VM$ depende de cómo evoluciona la ventaja del rey. Si su masa $I$ crece en la misma proporción que el premio, el concurso es invariante a la escala. La disipación relativa no cambia, pero el gasto absoluto se multiplica por $M$, y los entrantes gastan cada año alrededor de <<SPEND_SCALED>> veces la renta anual del segmento. Esto ayuda a entender que un solo intento cueste cientos de millones de dólares. Si, en cambio, la ventaja del rey es su comunidad actual y no crece con el premio, la barrera relativa se achica. Los entrantes gastarían entonces <<DYN_SPEND>> veces $V$, el <<DYN_SHARE>> del premio, y cada uno esperaría un beneficio del <<DYN_PROFIT>> de $V$.

El rey, por su parte, puede anticiparse a los entrantes. Supongamos que antes de que ellos decidan invierte un monto $y$ en defensa (contenido nuevo, eventos, actualizaciones) que se suma a su masa, de modo que $I$ pasa a ser $I+y$. Es la lógica de la inversión para disuadir la entrada de Dixit~\cite{dixit80} y de la persistencia del monopolio de Gilbert y Newbery~\cite{gn}. El rey elige $y$ para maximizar $VM\,(I+y)/S(I+y)-y$, donde $S(I+y)$ es la masa total que resulta del equilibrio de los entrantes dada su defensa. Con la ventaja observada, la defensa óptima es casi nula, porque el rey ya es lo bastante fuerte como para que la entrada no lo amenace. Cuando el premio crece más que su ventaja, en cambio, defenderse conviene. En ese caso el rey gasta <<DEF_SPEND>> veces $V$, el gasto de los entrantes baja de <<DYN_SPEND>> a <<DYN_SPEND_DEF>> veces $V$ y el beneficio de cada uno cae del <<DYN_PROFIT>> al <<DYN_PROFIT_DEF>> de $V$. Si entrar tiene además un costo fijo mayor que ese margen, competir contra un rey que se defiende tiene un valor esperado negativo, salvo para un producto claramente superior.

La Figura~\ref{fig:dyn} resume el juego. Cada panel muestra cómo cambian el gasto y el beneficio de los entrantes a medida que aumenta el valor del primer puesto $M$, manteniendo fija la ventaja del rey en el valor calibrado. El punto $M=1$ corresponde al concurso de la sección anterior, y la línea vertical marca el valor estimado para el top 10.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig16.png}\caption{Gasto en el concurso (izquierda) y beneficio esperado de cada entrante (derecha) según el valor del primer puesto $M$, con $I/V=<<IV>>$ y unos nueve entrantes. La línea azul supone un líder pasivo y la naranja un líder que invierte para defenderse, cuyo gasto de defensa aparece en línea punteada.}\label{fig:dyn}\end{figure}

\subsection{Entrada en nichos}
Los estudios medianos rara vez disputan los primeros puestos, y su decisión se parece más a la elección de un nicho. Para ese caso tomamos como referencia el modelo de diferenciación horizontal de Salop~\cite{salop}. Con libre entrada, el número de juegos en un nicho de demanda $D$ es proporcional a $\sqrt{D}$, de modo que la elasticidad de la entrada respecto de la demanda debería ser cercana a $0{,}5$. En las <<NTAGS>> etiquetas de la Sección~\ref{sec:congestion}, la regresión de $\log$(lanzamientos) en $\log$(demanda) da una elasticidad de <<SALOP>> (error estándar <<SALOP_SE>>). La entrada no responde al tamaño del nicho, y el coeficiente de la supervivencia sobre el logaritmo de la congestión es de <<CONG_COEF>> puntos porcentuales (error estándar <<CONG_SE>>). También en los nichos hay exceso de entrada, y se concentra en los más chicos y baratos de producir.

\subsection{Rentabilidad esperada de un proyecto}\label{sec:h4}
El modelo puede reducirse, por último, a la cuenta que haría una editora frente a un proyecto concreto. Si el proyecto tiene éxito con probabilidad $p$ y genera un valor $V$, y si al fracasar pierde $L$, que incluye el costo de desarrollo, su valor esperado es $E[\Pi]=pV-(1-p)L$. La inversión conviene cuando $V$ supera el umbral $V^*=(1-p)L/p$. La Tabla~\ref{tab:h4} calcula ese umbral para tres definiciones de éxito, tomando como $L$ la pérdida de \$200 millones que Warner Bros. registró por \emph{Suicide Squad}~\cite{wb}.
\begin{table}[H]\centering\small\begin{tabular}{@{}p{8.2cm}rr@{}}\toprule
Definición de éxito & $p$ & $V^*$ \\\midrule
Lanzamiento LS grande que sigue con 10.000 jugadores al año & <<PBIG10K>> & \$<<V_BIG10K>> M \\
Lanzamiento LS grande que conserva la mitad de su pico al año & <<PBIGHALF>> & \$<<V_BIGHALF>> M \\
Lanzamiento LS cualquiera que sigue con 1.000 jugadores al año & <<PALL>> & \$<<V_ALL>> mil M \\\bottomrule
\end{tabular}\caption{Valor del éxito necesario para que la inversión sea rentable. En las dos primeras filas la probabilidad está condicionada a haber logrado un lanzamiento grande, por lo que es una cota superior para un proyecto AAA.}\label{tab:h4}\end{table}
\noindent Para un proyecto AAA que logra un lanzamiento grande alcanza con un éxito de unos cientos de millones de dólares, una cifra plausible para un juego que cobra durante varios años. Con la probabilidad de un lanzamiento típico, en cambio, haría falta un éxito de \$<<V_ALL>> mil millones, más que todos los ingresos anuales de Electronic Arts por servicios en vivo (\$5.461 millones en el año fiscal 2025). La apuesta es razonable solo si la editora espera estar entre los pocos lanzamientos que consiguen tracción.

\section{Contraste de los mecanismos}\label{sec:mecanismos}
\subsection{Reacción de los líderes a la entrada}\label{sec:defensa}
El modelo predice que, con la ventaja que hoy tienen, los juegos establecidos no necesitan reaccionar a cada entrante. Para contrastarlo usamos el historial de anuncios oficiales de los 1.200 juegos más jugados, que tomamos como medida de su inversión en contenido. Para cada lanzamiento grande comparamos a los diez juegos establecidos más parecidos al entrante con juegos grandes no relacionados. En los meses $-1$ y $0$, los juegos establecidos que enfrentan un lanzamiento LS publican <<DEF0>> anuncios extra por mes, con un intervalo de confianza del 95\,\% de <<DEF0_LO>> a <<DEF0_HI>> y sobre una base de <<DEFBASE>>. En los meses 1 a 3 la diferencia es de <<DEFPOST>> (intervalo de <<DEFPOST_LO>> a <<DEFPOST_HI>>). Ninguna de las dos es distinta de cero. Los líderes que sí aceleran su calendario, un <<DEFSHARE>> de los casos, pierden <<DEFEFF>> puntos menos de jugadores (error estándar <<DEFEFF_SE>>), aunque esa asociación puede reflejar calendarios planificados de antemano.

\subsection{Origen de la persistencia}\label{sec:oligopolio}
La persistencia de los líderes puede tener tres orígenes. Con externalidades de red, el valor de un juego aumenta con la cantidad de personas que lo juegan. Con costos de cambio, abandonarlo implica perder el progreso acumulado y las relaciones dentro del juego. Con economías de escala en la producción de contenido, los juegos grandes pueden actualizarse a un costo menor por jugador. Si alguno de estos mecanismos domina, el mercado se comporta como un oligopolio natural del lado de la demanda, y la Tabla~\ref{tab:olig} contrasta cuatro de sus implicaciones observables.
\begin{table}[H]\centering\small\begin{tabular}{@{}>{\raggedright\arraybackslash}p{4.6cm}>{\raggedright\arraybackslash}p{5.4cm}>{\raggedright\arraybackslash}p{4.2cm}@{}}\toprule
Implicación & Resultado & Lectura \\\midrule
Los líderes persisten & Primer puesto, <<PERS1>> LS frente a <<PERS1N>> en el resto; top 3, <<PERS3>> frente a <<PERS3N>> & Se cumple y distingue a los LS \\
Los grandes crecen más (desvío de la ley de Gibrat~\cite{sutton}) & Pendiente del crecimiento sobre el tamaño de <<GIB_LS>> en los LS y <<GIB_NO>> en el resto (interacción $p=<<GIB_INT_P>>$) & Hay ventaja de tamaño, pero también fuera de los LS \\
Cada subgénero tiene un dueño & Relación entre el HHI de cada etiqueta y el peso de los juegos online, <<TC_COEF>> ($p=<<TC_P>>$, <<TC_N>> etiquetas) & No se cumple \\
Escala en el contenido & Elasticidad de los anuncios al tamaño de <<CS_LS>> en los LS y <<CS_NO>> en el resto, con <<CS_LEVEL>> veces más anuncios en los LS & Se cumple en todos los juegos \\\bottomrule
\end{tabular}\caption{Implicaciones observables de un oligopolio natural de demanda.}\label{tab:olig}\end{table}
\noindent De las cuatro implicaciones, solo la persistencia del líder distingue a los juegos como servicio. La ventaja de tamaño aparece también fuera del segmento, y los subgéneros no tienen un dueño claro. Tanto las externalidades de red como los costos de cambio predicen esa persistencia, y con datos agregados por juego no es posible separarlos.

\section{Robustez}\label{sec:robustez}
\paragraph{Clasificación.} Con la clasificación algorítmica, la masa LS también crece y su participación también cae (Tabla~\ref{tab:defs}). El modelo de Cox da una razón de riesgo de <<COXA>> (intervalo de <<COXA_LO>> a <<COXA_HI>>), frente a <<COXC>> con la lista manual. Una versión operativa, que agrega los juegos que publican al menos dos anuncios por mes, es la que muestra la caída de participación más chica.
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrrrr@{}}\toprule
Definición de LS & Jug. 2018 (M) & Jug. 2026 (M) & Part. 2018 & Part. 2026 & Pre-2018 \\\midrule
<<TAB_DEFS>>\bottomrule\end{tabular}\caption{Masa de jugadores LS según la definición utilizada.}\label{tab:defs}\end{table}
\paragraph{Umbrales.} Probamos umbrales de 500, 1.000 y 2.500 jugadores y los percentiles 95 y 99, y caídas del 10, 20 y 30\,\% como definición de fracaso. En todas las combinaciones la supervivencia de los LS supera a la de los online no LS, por entre <<GAP_LO>> y <<GAP_HI>> puntos con la lista manual y entre <<GAPA_LO>> y <<GAPA_HI>> con la algorítmica (Apéndice~\ref{app:grid}).
\paragraph{Ciclos de vida sin umbrales.} Para no depender de ningún umbral, agrupamos con $k$-medias las trayectorias normalizadas de los dos primeros años de <<ARCH_N>> lanzamientos con tracción. El coeficiente de silueta~\cite{rousseeuw} elige <<ARCH_K>> arquetipos, una meseta y dos formas de caída inmediata (Figura~\ref{fig:arch}). La regla del 20\,\% reproduce esa partición, ya que el <<ARCH_PL_ALIVE>> de los juegos de la meseta están vivos al año según esa regla, y la meseta reúne al <<ARCH_PL_LS>> de los lanzamientos LS frente al <<ARCH_PL_NO>> de los demás.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/fig13.png}\caption{Arquetipos de ciclo de vida, centroides de $k$-medias. Lanzamientos 2018--2024 con una base de al menos 1.000 jugadores.}\label{fig:arch}\end{figure}
\paragraph{Diseño del estudio de eventos.} Una versión simple, con los 25 rivales más parecidos y un control sin emparejar, da una pérdida parecida en el mismo mes (<<RIV25>> por cada 100, $p=<<RIV25_P>>$), pero arrastra una tendencia previa que el emparejamiento corrige. Un estimador de diferencias en diferencias escalonadas~\cite{cs} no se puede aplicar directamente, porque un mismo rival recibe varios lanzamientos. Persiste una caída de los rivales en el mes previo al lanzamiento, coherente con la anticipación que generan las betas abiertas y las campañas de marketing.
\paragraph{Predicción temprana.} Un modelo que usa los tres primeros meses para predecir la supervivencia al año alcanza un AUC de <<EW_AUC>> fuera de muestra, el mismo que la regla simple de dividir los jugadores del mes 2 por el pico inicial (<<EW_NAIVE>>). Con datos mensuales no hay más información que esa.

\section{Conclusión}\label{sec:conclusion}
Este trabajo partió de una pregunta sencilla, por qué las editoras siguen invirtiendo en juegos como servicio en un mercado cada vez más competitivo. Los datos de Steam describen un mercado en el que la atención total crece poco con cada lanzamiento, ya que unos <<SUB>> de cada 100 jugadores de un juego nuevo salen de otros juegos, y en el que quien llega a los primeros puestos tiende a quedarse. En ese contexto la entrada se duplicó sin que mejorara la tasa de éxito de cada intento.

El modelo muestra que esta combinación no requiere suponer que las editoras se equivocan. El premio por llegar es una renta de varios años, unos <<M10>> años de ingresos para un lugar en el top 10, y un lanzamiento que logra tracción tiene una probabilidad apreciable de alcanzarlo, ya que el <<PTOP10>> de los lanzamientos LS grandes llegó al top 10 en sus dos primeros años. Para cada editora, entonces, entrar es razonable. El problema aparece en el agregado. Calibrado con los datos, el concurso contra los juegos establecidos deja a cada entrante un beneficio esperado casi nulo, y en los nichos chicos se lanzan tantos juegos como en los grandes. Ahora bien, la apuesta solo cierra para quien espera estar muy por encima de la tasa base, lo que sugiere que los entrantes están seleccionados o que confían demasiado en sus posibilidades.

Los resultados tienen límites que conviene tener presentes. Miden la actividad en Steam, es decir en PC, y dejan fuera las consolas, los móviles y otras tiendas, donde están Fortnite, League of Legends o Valorant. Son flujos mensuales agregados por juego y no trayectorias de personas, por lo que los resultados de sustitución deben leerse como asociaciones robustas más que como efectos causales. Faltan además algunos juegos retirados, de modo que las tasas de éxito son una cota superior, y las calibraciones financieras se apoyan en cifras públicas de pocos casos. Tres extensiones fortalecerían el análisis. Con datos de costos e ingresos por título se podría estimar el modelo en lugar de calibrarlo, con datos de jugadores individuales a frecuencia semanal se podrían seguir los desplazamientos entre juegos, y una fuente más completa de juegos retirados permitiría afinar las tasas de éxito.

\clearpage
\begin{thebibliography}{99}\small
\bibitem{adh} Abadie, A., Diamond, A. y Hainmueller, J. (2010). Synthetic control methods for comparative case studies. \emph{Journal of the American Statistical Association}, 105(490), 493--505.
\bibitem{cs} Callaway, B. y Sant'Anna, P.~H.~C. (2021). Difference-in-differences with multiple time periods. \emph{Journal of Econometrics}, 225(2), 200--230.
\bibitem{cengiz} Cengiz, D., Dube, A., Lindner, A. y Zipperer, B. (2019). The effect of minimum wages on low-wage jobs. \emph{Quarterly Journal of Economics}, 134(3), 1405--1454.
\bibitem{stl} Cleveland, R.~B., Cleveland, W.~S., McRae, J.~E. y Terpenning, I. (1990). STL: A seasonal-trend decomposition procedure based on loess. \emph{Journal of Official Statistics}, 6(1), 3--73.
\bibitem{cox} Cox, D.~R. (1972). Regression models and life-tables. \emph{Journal of the Royal Statistical Society B}, 34(2), 187--220.
\bibitem{dixit80} Dixit, A. (1980). The role of investment in entry-deterrence. \emph{Economic Journal}, 90(357), 95--106.
\bibitem{ea} Electronic Arts (2025). Form 10-K, año fiscal 2025. \url{https://www.sec.gov/Archives/edgar/data/712515/000071251525000022/ea-20250331.htm}.
\bibitem{gn} Gilbert, R.~J. y Newbery, D.~M.~G. (1982). Preemptive patenting and the persistence of monopoly. \emph{American Economic Review}, 72(3), 514--526.
\bibitem{ht} Horvitz, D.~G. y Thompson, D.~J. (1952). A generalization of sampling without replacement from a finite universe. \emph{Journal of the American Statistical Association}, 47(260), 663--685.
\bibitem{km} Kaplan, E.~L. y Meier, P. (1958). Nonparametric estimation from incomplete observations. \emph{Journal of the American Statistical Association}, 53(282), 457--481.
\bibitem{ks} Katz, M.~L. y Shapiro, C. (1985). Network externalities, competition, and compatibility. \emph{American Economic Review}, 75(3), 424--440.
\bibitem{klemperer} Klemperer, P. (1987). Markets with consumer switching costs. \emph{Quarterly Journal of Economics}, 102(2), 375--394.
\bibitem{konrad} Konrad, K.~A. (2009). \emph{Strategy and Dynamics in Contests}. Oxford University Press.
\bibitem{mw} Mankiw, N.~G. y Whinston, M.~D. (1986). Free entry and social inefficiency. \emph{RAND Journal of Economics}, 17(1), 48--58.
\bibitem{neyman} Neyman, J. (1934). On the two different aspects of the representative method. \emph{Journal of the Royal Statistical Society}, 97(4), 558--625.
\bibitem{rosen} Rosen, S. (1981). The economics of superstars. \emph{American Economic Review}, 71(5), 845--858.
\bibitem{rousseeuw} Rousseeuw, P.~J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. \emph{Journal of Computational and Applied Mathematics}, 20, 53--65.
\bibitem{salop} Salop, S.~C. (1979). Monopolistic competition with outside goods. \emph{Bell Journal of Economics}, 10(1), 141--156.
\bibitem{sutton} Sutton, J. (1997). Gibrat's legacy. \emph{Journal of Economic Literature}, 35(1), 40--59.
\bibitem{tt} Take-Two Interactive (2025). Resultados del cuarto trimestre y del año fiscal 2025. \url{https://www.businesswire.com/news/home/20250515273132/en}.
\bibitem{tullock} Tullock, G. (1980). Efficient rent seeking. En J.~M. Buchanan, R.~D. Tollison y G. Tullock (eds.), \emph{Toward a Theory of the Rent-Seeking Society}, 97--112. Texas A\&M University Press.
\bibitem{vgc} Video Games Chronicle (2024). Cobertura del cierre de Firewalk Studios y estimaciones de costo de \emph{Concord} (no confirmadas por Sony). \url{https://videogameschronicle.com/news/firewalk-posts-farewell-message-as-cost-of-sonys-concord-deal-reportedly-revealed}.
\bibitem{wb} Warner Bros. Discovery (2024). Resultados del primer trimestre de 2024: deterioro de \$200 millones asociado a \emph{Suicide Squad: Kill the Justice League}. Cobertura: \url{https://gamingbolt.com/suicide-squad-kill-the-justice-league-contributes-to-200-million-impact-on-warner-bros-revenue}.
\end{thebibliography}

\clearpage
\appendix
\section{Datos}\label{app:datos}
\begin{table}[H]\centering\small\begin{tabular}{@{}p{3.2cm}p{5.4cm}p{5.6cm}@{}}\toprule
Fuente & Aporta & Límites \\\midrule
SteamCharts (\url{https://steamcharts.com}) & Promedio y pico mensual de jugadores por juego desde julio de 2012 & Sitio de terceros, sin datos para juegos casi sin jugadores (error 500) \\
Buscador de la tienda de Steam & Catálogo de <<FRAMEN>> juegos, con fecha, precio, reseñas y etiquetas principales & Excluye juegos retirados y muestra la fecha de la versión 1.0 \\
Volcado de la tienda (FronkonGames, Hugging Face, cc-by-4.0) & Categorías, géneros y descripciones de 124.146 juegos, incluidos los retirados & Foto del 8 de noviembre de 2026 \\
API de noticias de Steam & Anuncios oficiales de los desarrolladores & Mide la cantidad de anuncios, no el tamaño del contenido \\\bottomrule
\end{tabular}\caption{Fuentes. El historial se descargó el 23 y 24 de noviembre de 2026.}\end{table}
\noindent\textbf{Huecos.} Las páginas con error 500 en SteamCharts son deterministas y corresponden a juegos con casi cero jugadores. Todos los juegos con un pico de al menos 1.000 jugadores tienen datos, por lo que los huecos no afectan la medición de la masa.

\noindent\textbf{Diseño muestral.} La muestra de lanzamientos se estratificó por número de reseñas (Tabla~\ref{tab:estratos}). La ponderación por la inversa de la probabilidad de selección es insesgada con cualquier estratificación, y la elección de los estratos afecta solo la precisión. Con la varianza observada de la tasa de tracción, la asignación usada tiene <<NEY_ACT>> veces la varianza de la asignación óptima de Neyman~\cite{neyman}, frente a <<NEY_PROP>> veces la de un muestreo proporcional.
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrr@{}}\toprule
Estrato (lanzamientos 2018--2025) & Población & Muestra & $p$ \\\midrule
<<TAB_STRATA>>\bottomrule\end{tabular}\caption{Estratos de la muestra de lanzamientos. Incluye <<NSUPP>> juegos de acceso anticipado lanzados en 2018--2025 cuya versión 1.0 es posterior.}\label{tab:estratos}\end{table}

\section{Clasificación algorítmica}\label{app:clasif}
La clasificación algorítmica evalúa cada juego con la misma regla y usa solo información disponible al momento del lanzamiento. Considera cinco rasgos.
\begin{enumerate}[label=(\roman*)]
\item Si el juego es online, según sus categorías de juego en línea o sus etiquetas de servicio.
\item Si es gratuito.
\item Si tiene compras dentro del juego.
\item Si alguna de sus siete etiquetas principales corresponde a un género de servicio (MMO, \emph{battle royale}, \emph{hero}, \emph{extraction} o \emph{looter shooter}, MOBA, PvP, competitivo o cartas coleccionables).
\item Si su descripción menciona temporadas, pase de batalla, hoja de ruta, actualizaciones periódicas, eventos por tiempo limitado, partidas clasificatorias o cosméticos.
\end{enumerate}
Un juego es LS si es online, si es gratuito o tiene compras, y si además tiene una etiqueta o una descripción de servicio. Frente a la lista manual, en los <<NREV>> juegos revisados, la precisión es de <<PREC>> y la cobertura de <<REC>>. La regla es conservadora con los juegos pagos que se operan como servicio. La versión operativa agrega los juegos que publican al menos dos anuncios oficiales por mes en sus dos primeros años. No la usamos en los análisis de supervivencia, porque los juegos que mueren dejan de publicar y la definición quedaría contaminada por el resultado.

\section{Tablas complementarias}\label{app:tablas}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrr@{}}\toprule
Grupo de lanzamientos & Eventos & Pérdida por cada 100 & IC 95\,\% \\\midrule
<<TAB_HET>>\bottomrule\end{tabular}\caption{Jugadores que pierde el resto de Steam en tres meses por cada 100 que suma el juego nuevo. Los grupos medianos y los que conservan su audiencia tienen intervalos demasiado amplios para interpretarlos.}\label{tab:het}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrrrr@{}}\toprule
Etiqueta & Congestión & Lanz./año & Demanda (miles) & Vivos al año & Pre-2018 \\\midrule
<<TAB_CONG>>\bottomrule\end{tabular}\caption{Etiquetas de Steam (con su nombre original) más y menos congestionadas. La congestión es el número de lanzamientos por año por cada 1.000 jugadores, y la columna Pre-2018 indica la parte de la demanda que está en juegos anteriores a 2018.}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrr@{}}\toprule
Definición de LS & Razón de riesgo & IC 95\,\% & $p$ \\\midrule
<<TAB_COX>>\bottomrule\end{tabular}\caption{Modelo de Cox ponderado para los lanzamientos con tracción ($n=<<COX_N>>$), con controles por el logaritmo de la base, juego online, gratuito y año.}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrrr@{}}\toprule
 & LS & Resto de Steam & Permanencia (años) & $M$ \\\midrule
<<TAB_PERS>>\bottomrule\end{tabular}\caption{Probabilidad de seguir en el top un año después, permanencia esperada $1/(1-s)$ y valor del primer puesto $M$ con $\delta=0{,}9$.}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}>{\raggedright\arraybackslash}p{5.4cm}rrrrr@{}}\toprule
Arquetipo & $n$ & Todos & LS manual & LS algor. & No LS \\\midrule
<<TAB_ARCH>>\bottomrule\end{tabular}\caption{Distribución de los lanzamientos por arquetipo de ciclo de vida.}\end{table}

\section{Matriz de robustez}\label{app:grid}
{\scriptsize\setlength{\tabcolsep}{2.5pt}\begin{longtable}{@{}lllrrrrrr@{}}\toprule Umbral & Definición & Grupo & Con tracción & Tracción & Vivos al año & $S_{12}$ (10\,\%) & $S_{12}$ (20\,\%) & $S_{12}$ (30\,\%) \\\midrule\endhead
<<TAB_GRID>>\bottomrule\caption{Tracción, supervivencia al año y supervivencia de Kaplan--Meier a 12 meses entre los que lograron tracción, por umbral, definición y evento de fracaso.}\end{longtable}}

\section{Reproducibilidad}
El código está en la carpeta \texttt{live-service-paradox/}. El comando \texttt{python run\_all.py} rehace el análisis, las figuras y este documento a partir de los datos descargados, y \texttt{python run\_all.py -{}-collect} vuelve a descargarlos. Las dependencias están en \texttt{requirements.txt}.
\end{document}
"""


def main() -> None:
    N = collect()
    out = ROOT / "reports" / "latex" / "paper.tex"
    out.write_text(re.sub(r"\bLS\b", "GaaS", fill(TEMPLATE, N)), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
