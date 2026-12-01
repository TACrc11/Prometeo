"""Non-technical report version -> reports/latex/informe.tex."""
from __future__ import annotations

import re

from common import ROOT
from numbers_doc import collect, fill

TEMPLATE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[spanish,es-noshorthands]{babel}
\usepackage{prometeo}
\usepackage{booktabs,float,microtype,array}
\usepackage[a4paper,margin=2.4cm,headheight=14pt]{geometry}
\usepackage[hidelinks]{hyperref}\usepackage{xurl}
\renewcommand{\arraystretch}{1.15}
\setlength{\parskip}{4pt}
\newcommand{\cifra}[2]{\begin{minipage}[t]{0.31\linewidth}{\sffamily\color{pBlue}\fontsize{24}{26}\selectfont #1}\\[4pt]{\small\raggedright #2\par}\end{minipage}}
\newcommand{\recuadro}[1]{\begin{pbox}#1\end{pbox}}
\setdoc{El mercado de los\\ juegos como servicio}{Por qué las editoras siguen apostando a los juegos como servicio aunque casi todos fracasan}{}{Versión corta · informe}{30 de noviembre de 2026}{}
\begin{document}
\prometeocover

\recuadro{{\ttfamily\scriptsize\color{pGray}EN POCAS PALABRAS}\par\smallskip Los juegos como servicio (GaaS, por \emph{games as a service}) son juegos online que se actualizan durante años y se pagan con compras dentro del juego, y reúnen la mitad de los jugadores de Steam. Cada año se lanzan cientos y casi ninguno sobrevive, mientras los líderes de siempre conservan su lugar. Aun así, la cantidad de lanzamientos se duplicó. La razón es que llegar arriba vale mucho y por mucho tiempo, de modo que a cada empresa le conviene intentarlo, aunque entre todas terminen gastando casi todo lo que hay para ganar.}
\vspace{10pt}

\noindent\cifra{<<LS26>> M}{jugadores conectados en promedio a juegos como servicio en octubre de 2026, el doble que en 2018}\hfill
\cifra{<<LALIVE>>}{de los lanzamientos sigue con al menos 1.000 jugadores un año después}\hfill
\cifra{<<SUB>> de 100}{jugadores de un juego nuevo salen de otros juegos de Steam}
\vspace{12pt}

\noindent\cifra{<<PERS1>>}{de las veces el juego como servicio más jugado sigue primero un año después (<<PERS1N>> entre los demás juegos)}\hfill
\cifra{<<M10>> años}{de ingresos vale, en promedio, un lugar en el top 10}\hfill
\cifra{<<PTOP10>>}{de los lanzamientos grandes llega al top 10 en dos años}

\section{De qué hablamos}
Un juego como servicio no se termina cuando se compra. Es un juego online que recibe contenido nuevo durante años, como temporadas, eventos o personajes, y que se financia con compras dentro del juego. Counter-Strike~2, Dota~2, Apex Legends y Marvel Rivals son ejemplos. Para las grandes editoras este modelo es el centro del negocio. Electronic Arts obtuvo \$5.461 millones de sus \$7.463 millones de ingresos de servicios en vivo en su año fiscal 2025, casi tres de cada cuatro dólares, y Take-Two atribuyó el 80\,\% de sus reservas netas al gasto recurrente de los jugadores.

Los fracasos, sin embargo, también son enormes. Warner Bros. registró una pérdida de \$200 millones por \emph{Suicide Squad: Kill the Justice League}, y Sony cerró \emph{Concord} semanas después de su lanzamiento, con pérdidas que la prensa estimó entre \$200 y \$400 millones. Este informe busca explicar por qué las empresas siguen entrando aunque sea tan difícil. Para eso armamos una base con la actividad mensual de más de 12.000 juegos de Steam y una muestra de unos <<POPEST>> mil lanzamientos entre 2018 y 2025.

\section{Un mercado más grande, pero más repartido}
Medimos el tamaño de cada juego con el promedio de jugadores conectados al mismo tiempo, mes a mes. En octubre de 2026 había en promedio <<LS26>> millones de personas jugando a juegos como servicio en Steam, más que toda la población de Uruguay y el doble que en 2018 (Figura~\ref{fig:masa}). En el mismo período, sin embargo, el resto de Steam creció todavía más rápido, y la porción de los juegos como servicio en el total pasó del <<SH18>> al <<SH26>>.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/figB0.png}\caption{Jugadores conectados en promedio al mismo tiempo en Steam, en millones.}\label{fig:masa}\end{figure}

\section{Los líderes conservan su lugar}
Para estudiar cómo compiten los juegos como servicio usamos teoría de juegos, con un concurso de Tullock modificado que llamamos \emph{Take-Down the King}. En ese juego los aspirantes invierten para desplazar al líder, y el líder parte con la ventaja de su comunidad. Los datos muestran que esa ventaja es grande. El <<PRE>> de los jugadores de juegos como servicio está en títulos lanzados antes de 2018, y el juego como servicio más jugado sigue primero un año después el <<PERS1>> de las veces, mientras que entre los demás juegos eso pasa solo el <<PERS1N>> de las veces (Figura~\ref{fig:trono}). Una explicación probable es que en estos juegos nadie juega solo. El jugador va donde están sus amigos y donde encuentra partidas rápido, y cambiar de juego le cuesta años de progreso, cosméticos y rango.

Llegar arriba es difícil, pero no imposible. Desde 2018, <<NDETH>> juegos como servicio nuevos entraron al top 10, entre ellos Apex Legends, Marvel Rivals, Delta Force y ARC Raiders. Los tres primeros lugares, en cambio, siguen ocupados por Counter-Strike~2, Dota~2 y PUBG, los mismos de hace casi una década.
\begin{figure}[H]\centering\includegraphics[width=0.92\linewidth]{figs/fig18.png}\caption{Probabilidad de que un juego del top siga allí un año después, juegos como servicio y resto de Steam.}\label{fig:trono}\end{figure}

\section{Muchos lo intentan, pocos se establecen}
Entre 2018 y 2025 se lanzaron en promedio unos <<LS_PER_YEAR>> juegos como servicio por año, y el ritmo casi se duplicó en el período. De esos, unos <<LS_REACH_PER_YEAR>> por año llegan a tener 1.000 jugadores conectados al mismo tiempo en sus primeros meses, la base mínima que necesita un juego como servicio para sostenerse, unos 9 superan los 15.000 y unos 4 terminan entrando al top 10 (Figura~\ref{fig:embudo}). La probabilidad de establecerse no mejoró con los años. Lo que creció es la cantidad de intentos.

Los juegos como servicio que sí arrancan bien aguantan más que el resto. Un año después, el <<KMLS>> conserva al menos una quinta parte de su público inicial, frente al <<KMO>> de los demás juegos online.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/figB1.png}\caption{De los lanzamientos a la cima, juegos como servicio por año, promedio 2018--2025.}\label{fig:embudo}\end{figure}

\section{Lo que gana uno lo pierde otro}
Cuando sale un juego como servicio grande casi no llega gente nueva a Steam. Para medirlo comparamos qué pasa en el resto de la plataforma cuando sale un juego grande. De cada 100 jugadores que gana el juego nuevo en sus primeros tres meses, unos <<SUB>> los pierde el resto de Steam (Figura~\ref{fig:sustitucion}). Unos <<RIV3>> salen de sus competidores directos, que no los recuperan en todo el año, y el resto sale de juegos de otros géneros. La competencia, entonces, es por el tiempo libre de los jugadores en general.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/figB2.png}\caption{De dónde vienen 100 jugadores de un lanzamiento grande en sus primeros tres meses. Es una estimación central y el margen de error es amplio.}\label{fig:sustitucion}\end{figure}

\section{Dónde hay espacio y dónde no}
Fuera de los grandes GaaS, la competencia se da género por género. En los géneros de juegos chicos y baratos de producir, como las plataformas 2D o las novelas visuales, salen decenas de juegos por año por cada 1.000 jugadores y casi ninguno sobrevive (Figura~\ref{fig:nichos}). En esos géneros casi no hay GaaS. En los géneros donde viven los juegos como servicio, como los disparos o la supervivencia, salen pocos juegos por jugador, pero más del 60\,\% del público está en juegos de antes de 2018, así que entrar ahí es competir contra los líderes de la sección anterior. La cantidad de lanzamientos no sigue a la cantidad de gente que juega cada género.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs/figB3.png}\caption{Lanzamientos por año por cada 1.000 jugadores del género, y porcentaje de los lanzamientos que sigue con 1.000 jugadores un año después. En naranja, los géneros saturados.}\label{fig:nichos}\end{figure}

\section{Por qué siguen entrando}
Porque cuando sale bien, sale muy bien. Un juego como servicio que entra al top 10 suele quedarse ahí unos <<TEN10>> años y factura durante todo ese tiempo. Como un dólar que llega más adelante vale un poco menos que uno de ahora, esos años equivalen a cobrar <<M10>> años de ingresos actuales. Y un lanzamiento que arranca fuerte tiene una probabilidad razonable de llegar, ya que el <<PTOP10>> de los lanzamientos grandes entró al top 10 en sus dos primeros años.

La cuenta de una editora se entiende mejor con un ejemplo. Supongamos que arriesga \$200 millones, lo que perdió Warner cuando fracasó \emph{Suicide Squad}. Si el juego ya arrancó fuerte, sigue con más de 10.000 jugadores un año después en el <<PBIG10K>> de los casos. Como gana más veces de las que pierde, le alcanza con que el éxito deje unos \$<<V_BIG10K>> millones de ganancia para que la apuesta valga la pena. Para un lanzamiento cualquiera, que se establece solo en el <<PALL>> de los casos, el éxito tendría que dejar \$<<V_ALL>> mil millones, más que todo lo que Electronic Arts factura en un año por servicios en vivo. Para que valga la pena arriesgar tanto, entonces, las editoras parecen esperar que su juego esté entre los pocos que arrancan fuerte.

El problema aparece cuando se suman todas. Supongamos, como cuenta ilustrativa, que los jugadores gastan \$1.000 millones por año en estos juegos. En el concurso de \emph{Take-Down the King} ajustado con los datos, unos nueve estudios grandes por año compiten por esos jugadores contra líderes que retienen el <<INC_SHARE>>. Cada estudio invierte unos \$36 millones y espera vender, en promedio, unos \$38 millones, así que su ganancia esperada es de poco más de \$1 millón. Entre los nueve invierten más de \$300 millones para que, la mayoría de las veces, el líder siga donde estaba. Los economistas llaman a esto \emph{exceso de entrada}. Cada decisión es razonable por separado, y la suma da un mercado sobrepoblado.

\section{Qué significa}
\begin{itemize}
\item \textbf{Para las grandes editoras.} Con una pérdida posible de \$200 millones por proyecto, la apuesta cierra solo si el lanzamiento arranca fuerte. Los dos primeros meses ya anticipan casi todo, así que conviene medir temprano y cortar rápido lo que no despega.
\item \textbf{Para los estudios medianos.} El riesgo mayor está en el amontonamiento. En plataformas 2D o novelas visuales salen más de 15 juegos por año por cada 1.000 jugadores y casi ninguno sigue activo al año, mientras que en estrategia por turnos o en juegos bélicos sale menos de uno.
\item \textbf{Para quien analiza el sector.} De cada 100 jugadores que suma un lanzamiento grande, unos <<SUB>> salen de otros juegos. Proyectar el tamaño del mercado a partir de los éxitos lo sobreestima, porque cuenta como crecimiento lo que en realidad es una mudanza.
\end{itemize}

\section{Qué no dicen estos datos}
\begin{itemize}
\item Miden solo Steam, es decir la computadora. Fortnite, League of Legends o Valorant, que están en otras plataformas, quedan afuera.
\item Miden jugadores conectados al mismo tiempo, no ventas ni ganancias.
\item Muestran qué pasa con los juegos y no con las personas. Sabemos que un juego pierde jugadores cuando sale otro, pero no podemos seguir a cada jugador.
\item Faltan algunos juegos que ya fueron retirados de la tienda, como \emph{Concord}, así que las tasas de éxito reales son, si acaso, más bajas.
\item Los montos de dinero son ilustrativos, porque se apoyan en unas pocas cifras públicas.
\end{itemize}

\recuadro{{\ttfamily\scriptsize\color{pGray}CÓMO SE HIZO}\par\smallskip Descargamos el historial mensual de jugadores conectados de <<NAPPS>> juegos de Steam (2012--2026) y una muestra aleatoria de <<NSAMPLED>> lanzamientos de 2018 a 2025 que incluye juegos chicos y retirados, ponderada para representar a todos. Los juegos como servicio se identificaron a mano entre los más jugados y, como control, con una regla automática que da los mismos resultados. El impacto de cada lanzamiento sobre el resto se estimó comparando cada juego afectado con juegos parecidos que no competían con el entrante. Los detalles, las pruebas de robustez y el modelo están en la versión larga de este trabajo.}

\vspace{6pt}
\noindent{\small\textbf{Fuentes.} Actividad de jugadores de SteamCharts (\url{https://steamcharts.com}), con datos hasta octubre de 2026. Catálogo de la tienda de Steam y del volcado público FronkonGames (Hugging Face). Cifras financieras de Electronic Arts (formulario 10-K del año fiscal 2025), Take-Two Interactive (resultados del año fiscal 2025) y Warner Bros. Discovery (resultados del primer trimestre de 2024), y estimaciones de prensa sobre \emph{Concord} (Video Games Chronicle, 2024, no confirmadas por Sony). Ideas económicas de S. Rosen, ``The economics of superstars'' (1981), G. Tullock, ``Efficient rent seeking'' (1980), y N.~G. Mankiw y M.~D. Whinston, ``Free entry and social inefficiency'' (1986).}

\end{document}
"""


def main() -> None:
    N = collect()
    out = ROOT / "reports" / "latex" / "informe.tex"
    tex = re.sub(r"\bLS\b", "GaaS", fill(TEMPLATE, N))
    out.write_text(tex, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
