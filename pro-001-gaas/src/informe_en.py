"""English version of the non-technical report -> reports/latex/informe_en.tex."""
from __future__ import annotations

import re

from common import ROOT
from numbers_doc import collect, fill

TEMPLATE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[english]{babel}
\usepackage{prometeo}
\usepackage{booktabs,float,microtype,array}
\usepackage[a4paper,margin=2.4cm,headheight=14pt]{geometry}
\usepackage[hidelinks]{hyperref}\usepackage{xurl}
\renewcommand{\arraystretch}{1.15}
\setlength{\parskip}{4pt}
\newcommand{\cifra}[2]{\begin{minipage}[t]{0.31\linewidth}{\sffamily\color{pBlue}\fontsize{24}{26}\selectfont #1}\\[4pt]{\small\raggedright #2\par}\end{minipage}}
\newcommand{\recuadro}[1]{\begin{pbox}#1\end{pbox}}
\renewcommand{\pdocseries}{Original research}
\renewcommand{\pauthorrole}{AUTHOR}
\renewcommand{\pdocshort}{The market for games as a service}
\setdoc{The market for\\ games as a service}{Why publishers keep betting on games as a service even though almost all of them fail}{}{Short version · report}{30 November 2026}{}
\begin{document}
\prometeocover

\recuadro{{\ttfamily\scriptsize\color{pGray}IN SHORT}\par\smallskip Games as a service (GaaS) are online games that are updated for years and paid for with in-game purchases, and they gather half of all Steam players. Hundreds are launched every year and almost none survive, while the usual leaders keep their place. Even so, the number of launches doubled. The reason is that reaching the top is worth a lot and for a long time, so every company has an incentive to try, even though together they end up spending almost everything there is to win.}
\vspace{10pt}

\noindent\cifra{<<LS26>> M}{average concurrent players in games as a service in October 2026, twice as many as in 2018}\hfill
\cifra{<<LALIVE>>}{of launches still have at least 1,000 players a year later}\hfill
\cifra{<<SUB>> of 100}{players of a new game come from other Steam games}
\vspace{12pt}

\noindent\cifra{<<PERS1>>}{of the time the most played game as a service is still first a year later (<<PERS1N>> among other games)}\hfill
\cifra{<<M10>> years}{of revenue is what a place in the top 10 is worth, on average}\hfill
\cifra{<<PTOP10>>}{of large launches reach the top 10 within two years}

\section{What we are talking about}
A game as a service does not end when it is bought. It is an online game that receives new content for years, such as seasons, events or characters, and that is funded by in-game purchases. Counter-Strike~2, Dota~2, Apex Legends and Marvel Rivals are examples. For the large publishers this model is the core of the business. Electronic Arts obtained \$5,461 million of its \$7,463 million of revenue from live services in fiscal year 2025, almost three out of every four dollars, and Take-Two attributed 80\,\% of its net bookings to recurrent consumer spending.

The failures, however, are also huge. Warner Bros. recorded a \$200 million loss on \emph{Suicide Squad: Kill the Justice League}, and Sony shut down \emph{Concord} weeks after its launch, with losses the press estimated at between \$200 and \$400 million. This report sets out to explain why companies keep entering even though it is so hard. To do so we built a dataset with the monthly activity of more than 12,000 Steam games and a sample of about <<POPEST>> thousand launches between 2018 and 2025.

\section{A bigger market, but more spread out}
We measure the size of each game by the average number of players connected at the same time, month by month. In October 2026 there were on average <<LS26>> million people playing games as a service on Steam, more than the whole population of Uruguay and twice as many as in 2018 (Figure~\ref{fig:masa}). Over the same period, however, the rest of Steam grew even faster, and the share of games as a service in the total went from <<SH18>> to <<SH26>>.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/figB0.png}\caption{Average players connected at the same time on Steam, in millions.}\label{fig:masa}\end{figure}

\section{Leaders keep their place}
To study how games as a service compete we use game theory, with a modified Tullock contest that we call \emph{Take-Down the King}. In that game the challengers invest to displace the leader, and the leader starts with the advantage of its community. The data show that this advantage is large. <<PRE>> of the players of games as a service are in titles released before 2018, and the most played game as a service is still first a year later <<PERS1>> of the time, while among other games that happens only <<PERS1N>> of the time (Figure~\ref{fig:trono}). A likely explanation is that nobody plays these games alone. Players go where their friends are and where they find matches quickly, and switching games costs them years of progress, cosmetics and rank.

Reaching the top is hard, but not impossible. Since 2018, <<NDETH>> new games as a service entered the top 10, among them Apex Legends, Marvel Rivals, Delta Force and ARC Raiders. The three top places, by contrast, are still held by Counter-Strike~2, Dota~2 and PUBG, the same as almost a decade ago.
\begin{figure}[H]\centering\includegraphics[width=0.92\linewidth]{figs_en/fig18.png}\caption{Probability that a game in the top is still there a year later, games as a service and rest of Steam.}\label{fig:trono}\end{figure}

\section{Many try, few become established}
Between 2018 and 2025 an average of about <<LS_PER_YEAR>> games as a service were launched per year, and the pace almost doubled over the period. Of those, about <<LS_REACH_PER_YEAR>> per year reach 1,000 players connected at the same time in their first months, the minimum base a game as a service needs to sustain itself, about 9 exceed 15,000 and about 4 end up in the top 10 (Figure~\ref{fig:embudo}). The probability of becoming established did not improve over the years. What grew is the number of attempts.

Games as a service that do start well last longer than the rest. A year later, <<KMLS>> keep at least a fifth of their initial audience, against <<KMO>> of other online games.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/figB1.png}\caption{From launch to the top, games as a service per year, average 2018--2025.}\label{fig:embudo}\end{figure}

\section{What one gains, another loses}
When a large game as a service comes out, almost no new people arrive on Steam. To measure it we compare what happens in the rest of the platform when a large game comes out. Of every 100 players the new game gains in its first three months, about <<SUB>> are lost by the rest of Steam (Figure~\ref{fig:sustitucion}). About <<RIV3>> come from its direct competitors, which do not recover them during the whole year, and the rest come from games of other genres. Competition, then, is for players' free time in general.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/figB2.png}\caption{Where 100 players of a large launch come from in its first three months. It is a central estimate and the margin of error is wide.}\label{fig:sustitucion}\end{figure}

\section{Where there is room and where there is not}
Outside the large games as a service, competition happens genre by genre. In genres of small games that are cheap to produce, such as 2D platformers or visual novels, dozens of games come out each year for every 1,000 players and almost none survive (Figure~\ref{fig:nichos}). There are almost no games as a service in those genres. In the genres where games as a service live, such as shooters or survival games, few games come out per player, but more than 60\,\% of the audience is in games from before 2018, so entering there means competing against the leaders of the previous section. The number of launches does not follow the number of people who play each genre.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/figB3.png}\caption{Launches per year for every 1,000 players of the genre, and share of launches that still have 1,000 players a year later. In orange, the saturated genres.}\label{fig:nichos}\end{figure}

\section{Why they keep entering}
Because when it goes well, it goes very well. A game as a service that enters the top 10 usually stays there for about <<TEN10>> years and makes money during all that time. Since a dollar that arrives later is worth a little less than one that arrives now, those years are equivalent to collecting <<M10>> years of current revenue. And a launch that starts strong has a reasonable chance of getting there, since <<PTOP10>> of large launches entered the top 10 in their first two years.

A publisher's calculation is easier to understand with an example. Suppose it risks \$200 million, what Warner lost when \emph{Suicide Squad} failed. If the game has already started strong, it still has more than 10,000 players a year later in <<PBIG10K>> of cases. Since it wins more often than it loses, it is enough for success to leave about \$<<V_BIG10K>> million of profit for the bet to be worth it. For any launch, which becomes established in only <<PALL>> of cases, success would have to leave \$<<V_ALL>> billion, more than everything Electronic Arts makes from live services in a year. For risking so much to be worth it, then, publishers seem to expect their game to be among the few that start strong.

The problem appears when they are all added up. Suppose, as an illustrative calculation, that players spend \$1,000 million a year on these games. In the \emph{Take-Down the King} contest fitted to the data, about nine large studios a year compete for those players against leaders that retain <<INC_SHARE>>. Each studio invests about \$36 million and expects to sell, on average, about \$38 million, so its expected profit is just over \$1 million. Together the nine invest more than \$300 million so that, most of the time, the leader stays where it was. Economists call this \emph{excess entry}. Each decision is reasonable on its own, and the sum gives an overcrowded market.

\section{What it means}
\begin{itemize}
\item \textbf{For the large publishers.} With a possible loss of \$200 million per project, the bet only pays if the launch starts strong. The first two months already anticipate almost everything, so it pays to measure early and cut quickly what does not take off.
\item \textbf{For mid-sized studios.} The greatest risk is crowding. In 2D platformers or visual novels more than 15 games come out each year for every 1,000 players and almost none are still active after a year, while in turn-based strategy or war games fewer than one comes out.
\item \textbf{For those who analyse the sector.} Of every 100 players a large launch gains, about <<SUB>> come from other games. Projecting the size of the market from the successes overstates it, because it counts as growth what is really a move.
\end{itemize}

\section{What these data do not say}
\begin{itemize}
\item They only measure Steam, that is, the PC. Fortnite, League of Legends or Valorant, which are on other platforms, are left out.
\item They measure players connected at the same time, not sales or profits.
\item They show what happens to games and not to people. We know that a game loses players when another one comes out, but we cannot follow each player.
\item Some games already removed from the store are missing, such as \emph{Concord}, so the real success rates are, if anything, lower.
\item The money amounts are illustrative, because they rely on a few public figures.
\end{itemize}

\recuadro{{\ttfamily\scriptsize\color{pGray}HOW IT WAS DONE}\par\smallskip We downloaded the monthly history of concurrent players of <<NAPPS>> Steam games (2012--2026) and a random sample of <<NSAMPLED>> launches from 2018 to 2025 that includes small and removed games, weighted to represent all of them. Games as a service were identified by hand among the most played and, as a check, with an automatic rule that gives the same results. The impact of each launch on the rest was estimated by comparing each affected game with similar games that did not compete with the entrant. The details, the robustness checks and the model are in the long version of this work.}

\vspace{6pt}
\noindent{\small\textbf{Sources.} Player activity from SteamCharts (\url{https://steamcharts.com}), with data up to October 2026. Catalogue from the Steam store and the public FronkonGames dump (Hugging Face). Financial figures from Electronic Arts (Form 10-K, fiscal year 2025), Take-Two Interactive (fiscal year 2025 results) and Warner Bros. Discovery (first quarter 2024 results), and press estimates on \emph{Concord} (Video Games Chronicle, 2024, not confirmed by Sony). Economic ideas from S. Rosen, ``The economics of superstars'' (1981), G. Tullock, ``Efficient rent seeking'' (1980), and N.~G. Mankiw and M.~D. Whinston, ``Free entry and social inefficiency'' (1986).}

\end{document}
"""


def main() -> None:
    N = collect("en")
    out = ROOT / "reports" / "latex" / "informe_en.tex"
    out.write_text(re.sub(r"\bLS\b", "GaaS", fill(TEMPLATE, N)), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
