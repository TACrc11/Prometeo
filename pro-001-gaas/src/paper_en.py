"""English version of the technical paper -> reports/latex/paper_en.tex."""
from __future__ import annotations

import re

from common import ROOT
from numbers_doc import collect, fill

TEMPLATE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[english]{babel}
\usepackage{amsmath}
\usepackage{prometeo}
\usepackage{booktabs,float,microtype,array,longtable}
\usepackage[a4paper,margin=2.5cm,headheight=14pt]{geometry}
\usepackage[hidelinks]{hyperref}\usepackage{xurl}
\setlist{itemsep=2pt,topsep=4pt}
\renewcommand{\arraystretch}{1.12}
\renewcommand{\pdocseries}{Original research}
\renewcommand{\pabstractname}{ABSTRACT}
\renewcommand{\pauthorrole}{AUTHOR}
\renewcommand{\pdocshort}{The market for games as a service}
\setdoc{The market for\\ games as a service}{Excess entry in a market of concentrated attention. Evidence from Steam, 2012--2026}{}{Long version · technical paper}{30 November 2026}{}
\begin{document}
\prometeocover

\begin{abstract}
\noindent Games as a service (GaaS), which are updated for years and funded by purchases made after the sale, are the core of the business of the large publishers. Most of those that launch fail, however, and entry keeps growing anyway. This paper studies that apparent contradiction with a dataset built from public Steam data, which follows the monthly activity of <<NAPPS>> games between 2012 and 2026 and includes a weighted sample of the 2018--2025 launches, including those that never had players. The attention devoted to these games doubled over the period, but it stayed with the same titles as almost a decade ago, and a large part of what a successful launch gains is lost by other games. The number of launches also doubled without any improvement in the probability of success of each one, since only <<LALIVE>> keep a thousand players after a year. A Tullock contest in which entrants compete against established games, calibrated with these data, reproduces the pattern. Reaching the top spots is worth several years of revenue and every publisher has an incentive to try, but entrants as a whole spend almost all the value at stake and the expected profit of each one is close to zero. The paradox is then a case of excess entry.
\end{abstract}

\section{Introduction}
In fiscal year 2025, Electronic Arts obtained \$5,461 million of its \$7,463 million of revenue from live services~\cite{ea}, and Take-Two attributed 80\,\% of its net bookings to recurrent consumer spending~\cite{tt}. For the large publishers, the dominant model is no longer the game that is sold once but the one that stays active for years and is funded by later purchases. That bet, however, has a very high cost of failure. In 2024 Warner Bros. recorded a \$200 million impairment for \emph{Suicide Squad: Kill the Justice League}~\cite{wb}, and Sony shut down \emph{Concord} weeks after its launch, together with the studio that developed it, with losses that the press estimated at between \$200 and \$400 million~\cite{vgc}. Neither case slowed entry. About <<LAUNCH25>> games with a service model were released on Steam in 2025, almost twice as many as in 2018.

The intuitive answer is that the prize justifies the risk. But a large prize explains entry only if the probability of winning it is not negligible and if each launch attracts players who were not there before. If total attention grows little and keeps being concentrated in the same titles, what an entrant gains comes largely from other games, and each publisher's calculation changes. This paper measures those three magnitudes, the size of the prize, the probability of reaching it and the share of one game's success that is another's loss, and combines them in a model of the entry decision.

The data show that the attention devoted to games as a service doubled between 2018 and 2026, although the rest of Steam grew even faster. Within the segment that attention remains concentrated in titles released before 2018, and the game in first place keeps it a year later in <<PERS1>> of the cases, against <<PERS1N>> in the rest of the platform. The number of launches almost doubled over the same period, while the share that reaches a minimum audience stayed stable. And when a large launch succeeds, the rest of Steam loses about <<SUB>> players in the following three months for every 100 the new game gains, so the net expansion of the market is small.

To interpret these results we use a Tullock contest~\cite{tullock} in which entrants compete for the segment's attention against a group of established games that start with an advantage. Calibrated with the share of those games and the number of large launches per year, the model leaves each entrant an expected profit close to zero, even though reaching the top spots is worth several years of revenue. We then extend it to a repeated game, in which the prize is to displace the leader and keep its place, and in which the leader can invest to defend itself. The result is a case of excess entry in the sense of Mankiw and Whinston~\cite{mw}. Each publisher weighs the revenue it would obtain if it succeeds, but not the revenue the others lose, and the sum of individually reasonable decisions dissipates almost all the contested rent.

The paper draws on several literatures. Rosen~\cite{rosen} showed that when consumption requires time and attention, small differences in quality translate into large differences in demand, which helps to understand the concentration in a few titles. The persistence of leaders is consistent with network externalities~\cite{ks} and with switching costs~\cite{klemperer}. Contest theory~\cite{tullock,konrad} and the analysis of excess entry~\cite{mw} provide the framework of the model, and work on investment to deter entry~\cite{dixit80,gn} makes it possible to study the reaction of leaders. Our contribution is to measure these forces in a large digital market, with data that include the launches that failed instead of observing only those that succeeded.

Section~\ref{sec:datos} describes the data and Section~\ref{sec:hechos} presents the descriptive evidence. Section~\ref{sec:modelo} develops and calibrates the model, Section~\ref{sec:mecanismos} tests its mechanisms and Section~\ref{sec:robustez} gathers the robustness checks. Section~\ref{sec:conclusion} concludes.

\section{Data}\label{sec:datos}
\subsection{Sources}
The main source is SteamCharts, which publishes the monthly average and peak number of concurrent players of every Steam game since July 2012. The catalogue of <<FRAMEN>> games comes from the Steam store search. The characteristics of each game, such as its categories, genres and developers, come from a public dump of the store, and the frequency of its updates from the official Steam news API. The data run until October 2026, and Appendix~\ref{app:datos} details each source and its limits.

\subsection{Activity measure}
We measure each game's activity by its monthly average of concurrent players, $q_{it}$. Since a person plays one game at a time, the sum across games approximates the number of people in a match on Steam at a given moment. It is not a measure of unique users, sales or revenue. The share of game $i$ in month $t$ is $s_{it}=q_{it}/\sum_j q_{jt}$, and concentration is measured with the Herfindahl--Hirschman index, $HHI_t=10\,000\sum_i s_{it}^2$.

\subsection{Classification of games as a service}
We define a game as a service as a persistent online game that receives content continuously and is monetised after the purchase, because it is free to play, because it sells battle passes or microtransactions, or because it publishes periodic expansions. The games with the most players were classified by hand into two groups. The core (<<NA>> games, such as Counter-Strike~2, Dota~2 or Apex Legends) gathers the games in which the service is the product, and the extended group (<<NB>>) the weaker or hybrid cases, such as annual sports games with live modes. The rest are classified with a rule that counts online free-to-play or MMO games as GaaS (<<NP>> games). \emph{Idle} games, which run in the background, are not counted as GaaS.

Since the manual list was built by looking at the most played games, it could tilt the results towards successful cases. For that reason we repeat all the main results with an algorithmic classification that uses only information available at launch and applies the same rule to every game (Appendix~\ref{app:clasif}). Against the manual list, that classification has a precision of <<PREC>> and a recall of <<REC>>.

\subsection{Sample}
We work with two samples that answer different questions. To measure the total number of players we downloaded the history of every game with at least 500 reviews and of those released in 2018--2025 with at least 200. These are <<NAPPS>> games with data, covering about 96\,\% of players. That sample leaves out most of the launches that failed, so it cannot measure the probability of success. For that we drew a random sample of all launches from 2018 to 2025, stratified by number of reviews, which includes the long tail and games already removed from the store. These are <<NSAMPLED>> games that represent about <<POPEST>> thousand launches, and each one is weighted by the inverse of its selection probability~\cite{ht}. A game without a player history counts as a launch without an audience, which is the situation of <<NORECORD>> of launches.

The launch date requires special care. The store shows the date of version 1.0 and not that of early access, which is why Palworld appears in 2026 although it passed a million players in January 2024. We take as launch date the earliest of the store, the dump and the first month with real activity, which corrects the date of <<NREDATED>> games.

\section{Descriptive evidence}\label{sec:hechos}
This section documents five regularities in the data. The first four concern the large games and are the ones the model of Section~\ref{sec:modelo} seeks to explain. The fifth describes what happens in the niches.

\subsection{Size and concentration of attention}\label{sec:masa}
Figure~\ref{fig:masa} shows the evolution of the average number of concurrent players in each group of games. In October 2026 there were on average <<LS26>> million players in GaaS, <<LSMULT>> times the <<LS18>> million of October 2018. The rest of Steam grew faster, from <<NON18>> to <<NON26>> million, so the share of GaaS fell from <<SH18>> to <<SH26>>. The growth came with lower concentration across the platform. The five most played games on Steam went from holding <<T5_18>> of activity to holding <<T5_26>>, and the HHI fell from <<HHI18>> to <<HHI26>> (Table~\ref{tab:oct}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig1.png}\caption{Average concurrent players by group, in millions. The GaaS core gathers the games in which the service is the product, and the extended GaaS group the weaker or hybrid ones together with those classified by the automatic rule.}\label{fig:masa}\end{figure}
\begin{table}[H]\centering\small\begin{tabular}{@{}rrrrrrr@{}}\toprule
October & Total (M) & LS (M) & LS share & LS games $\geq$1,000 & Steam top 5 & HHI \\\midrule
<<TAB_OCT>>\bottomrule\end{tabular}
\caption{Average concurrent players in October of each year.}\label{tab:oct}\end{table}

\subsection{Persistence of leaders}\label{sec:conc}
Within the GaaS segment, by contrast, attention remains concentrated in old games. Figure~\ref{fig:vint} splits the GaaS players of each month by the year in which the game they play was originally released. In 2026, <<PRE>> play titles released before 2018 and only <<NEW22>> play titles released since 2022.

The top spots also change little. To measure it we compute, month by month, the probability that a game in the top $k$ is still there twelve months later. Figure~\ref{fig:trono} shows that among GaaS the first keeps its place <<PERS1>> of the time and those in the top 3 <<PERS3>>, against <<PERS1N>> and <<PERS3N>> in the rest of Steam. Further down there is more turnover. <<NDETH>> games released since 2018 held a place in the GaaS top 10 for at least six months (<<DETH>>), and in 2026 they hold <<NEWTOP10_26>> of those places. The three top spots, however, are still held by games from before 2018 (Table~\ref{tab:top}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig3.png}\caption{GaaS players by the original release year of the game. Counter-Strike~2 keeps the date of CS:GO, 2012.}\label{fig:vint}\end{figure}
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig18.png}\caption{Probability that a game in the top 1, 3, 5 or 10 is still in that group twelve months later, average 2013--2026.}\label{fig:trono}\end{figure}
\begin{table}[H]\centering\scriptsize
\begin{tabular}{@{}r>{\raggedright\arraybackslash}p{3.6cm}r>{\raggedright\arraybackslash}p{3.6cm}r@{}}\toprule
 & \multicolumn{2}{c}{2018} & \multicolumn{2}{c}{2026 (January--October)}\\\cmidrule(lr){2-3}\cmidrule(lr){4-5}
 & Game & Thousands & Game & Thousands \\\midrule
<<TAB_TOP>>\bottomrule\end{tabular}
\caption{The ten GaaS with the most average concurrent players, in thousands.}\label{tab:top}\end{table}

\subsection{Entry and survival}\label{sec:entrada}
Figure~\ref{fig:entrada} shows the estimated number of GaaS launches per year and how many of them reach 1,000 average players in their first three months. Launches went from about <<LAUNCH18>> in 2018 to <<LAUNCH25>> in 2025, with a maximum of <<LAUNCHMAX>> in <<LAUNCHMAXY>>. Those above the threshold went from <<SUCC18>> to <<SUCC25>> per year, so the success rate stayed between <<RATE18>> and <<RATE25>>. We chose the 1,000-player threshold because it roughly separates the top 1\,\% of all launches (the 99th percentile of the base is <<P99>> players), and Section~\ref{sec:robustez} shows that the results do not depend on that choice.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig8.png}\caption{GaaS launches per year and number that reach 1,000 players in their first three months, weighted estimate.}\label{fig:entrada}\end{figure}

Table~\ref{tab:reach} compares GaaS launches with other online games and with the rest. A GaaS has the same probability of gaining traction as another online game (<<LREACH>> against <<OREACH>>), but keeps it better. After a year, <<LALIVE>> of GaaS and <<OALIVE>> of non-GaaS online games still have 1,000 players. The difference also appears among those that gained traction. Figure~\ref{fig:km} shows, for them, the share that stays above 20\,\% of its initial audience as the months go by, estimated with a weighted Kaplan--Meier~\cite{km}. After a year, <<KMLS>> of GaaS remain above that level, against <<KMO>> of non-GaaS online games. If we also control for the size of the launch, the type of game, the price and the year, a proportional hazards model~\cite{cox} estimates a hazard of decline for GaaS between <<COXRED_LO>> and <<COXRED_HI>> lower.
\begin{table}[H]\centering\small\begin{tabular}{@{}lrcc@{}}\toprule
Group & Launches & Reaches 1,000 [95\,\% CI] & Still 1,000 after a year [95\,\% CI] \\\midrule
<<TAB_REACH>>\bottomrule\end{tabular}
\caption{Launches 2018--2025, weighted estimate with stratified \emph{bootstrap} intervals.}\label{tab:reach}\end{table}
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig6.png}\caption{Share of launches with traction that stays above 20\,\% of its initial audience, by months since launch (weighted Kaplan--Meier).}\label{fig:km}\end{figure}

\subsection{Substitution between games}\label{sec:eventos}
If launches mainly attracted new players, entry would be less paradoxical, because one game's success would not reduce the audience of the others. To measure how much of what a new game gains is a loss for others, we treat as events the <<NEV>> launches from 2019 to 2025 that exceeded 15,000 average players in their first three months (<<NEV_LS>> GaaS and <<NEV_NO>> non-GaaS). We call $Q_{ek}$ the players of the new game in month $k$ relative to launch $e$, and $T^{ex}_{ek}$ those of the rest of Steam, both seasonally adjusted~\cite{stl}. We estimate
\begin{equation}\Delta T^{ex}_{ek}=\alpha_e+\sum_{\ell=0}^{3}\gamma_\ell\,\Delta Q_{e,k-\ell}+\varepsilon_{ek},\end{equation}
with errors clustered by event. The sum $\sum_\ell\gamma_\ell$ measures how much the rest of Steam changes for each player the new game gains. A value of 0 would indicate pure market expansion, and one of $-1$, pure substitution.

Figure~\ref{fig:agg} shows that cumulative response as the months go by. For every 100 players a large launch gains, the rest of Steam loses <<SUB>> in three months, with a 95\,\% confidence interval from <<SUB_LO>> to <<SUB_HI>>. The result holds for the largest launches (<<SUB_BIG>>, with an interval from <<SUB_BIG_LO>> to <<SUB_BIG_HI>>) and when excluding sequels and annual editions (<<SUB_NOSUC>>), which rules out that it is only players moving within the same franchise (Table~\ref{tab:het}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig9.png}\caption{Cumulative change in the players of the rest of Steam for each player the new game gains, with 95\,\% confidence intervals. A value of $-1$ indicates full substitution.}\label{fig:agg}\end{figure}

It remains to find out who loses those players. For direct rivals we use a stacked difference-in-differences design~\cite{cengiz}. We count as rivals all active games that share specific tags with the entrant, weighted by their similarity, and compare each one with the five unrelated games whose trajectory in the previous twelve months is most similar~\cite{adh}. With event fixed effects, the rivals of a new GaaS lose <<RIV0>> players for every 100 of the entrant in the same month (standard error <<RIV0_SE>>) and <<RIV3>> in three months, over <<RIV_NEV>> events with enough history. A placebo that assigns a fake launch date twelve months before the real one shows no loss (<<PLAC>> per 100, $p=<<PLAC_P>>$). Figure~\ref{fig:match} compares the trajectory of the rivals with that of their controls and shows that the loss is not reversed, since between months 10 and 12 the rivals remain <<RIVLATE>>\,\% below. The remaining <<OTHER_SUB>> players out of 100 come from games that do not resemble the entrant, which indicates that competition is for playing time in general.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig14.png}\caption{Difference between the rivals of GaaS launches and their controls, matched on their trajectory in months $-12$ to $-2$. The real date and the placebo are shown, with 95\,\% confidence intervals.}\label{fig:match}\end{figure}

\subsection{Congestion by subgenre}\label{sec:congestion}
Outside the large launches, entry is spread across niches. For each of the <<NTAGS>> Steam tags with enough sample we measure congestion as the number of launches per year for every 1,000 players the niche gathers. Figure~\ref{fig:cong} relates that congestion to the share of launches still active after a year. The most congested niches, such as 2D platformers or visual novels, receive dozens of launches for every 1,000 players, and almost no launch survives in them. The correlation between the logarithm of congestion and survival is <<CONG_CORR>> (Appendix~\ref{app:tablas}).
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig12.png}\caption{Congestion and survival by Steam tag. The size of each point is the number of players in the niche in 2025.}\label{fig:cong}\end{figure}

\section{Model}\label{sec:modelo}
The evidence of the previous section suggests that entry works like a contest. Total attention grows little with each launch, established games start with an advantage and each entrant competes for a share of the same total. In this section we formalise that idea with a Tullock contest to which we add a group of established games, calibrate it with the data and extend it in three directions.

\subsection{Entry contest}
Let $V$ be the players' annual spending in the segment, in time or in money. The established games have an effective mass $I$, which summarises their community, accumulated content and reputation, and in this version of the model they do not act strategically. Each of the $n$ entrants invests $x_i$ in development, content and marketing and obtains the share $x_i/(X+I)$ of the total, where $X=\sum_j x_j$. This is the Tullock contest~\cite{tullock} with a passive participant of size $I$. Each entrant maximises $\pi_i=V\,x_i/(X+I)-x_i$, and in the symmetric equilibrium, calling $S=nx+I$ the total mass,
\begin{equation}nS^2-V(n-1)\,S-V\,I=0,\qquad x^*=\frac{S-I}{n},\qquad \pi^*=V\frac{x^*}{S}-x^*.\end{equation}
Each entrant's share and profit fall when $I$ or $n$ increase, and if $I\geq V$ no entrant invests~\cite{konrad}. As the number of entrants grows, aggregate spending approaches the contestable value, $V-I$, and the expected profit tends to zero. This rent dissipation is the form that the excess entry of Mankiw and Whinston~\cite{mw} takes here. Each entrant includes in its calculation the demand it obtains, but not the demand the others lose, and that is why free entry leads to more competitors than would be best for the whole.

\subsection{Calibration}
The model is pinned down by two observable magnitudes. In equilibrium, the share of established games is $I/S$, and in the data the GaaS released before 2018 gather <<INC_SHARE>> of the segment's players. The number of entrants $n$ corresponds to the large GaaS launches, of which there were <<NENT>> per year between 2019 and 2025. With these values, $I/V=<<IV>>$.

Consider what this implies for a typical year. Each entrant invests the equivalent of <<EFFORT_EACH>> of what players spend in the segment and obtains, on average, <<SHARE_EACH>>. The difference, <<PROFIT_EACH>> of $V$, is all its expected profit, while the joint spending of entrants reaches <<DISSIP>> of $V$. With the advantage that established games currently have, the segment is close to full rent dissipation.

\subsection{The Take-Down the King game}\label{sec:dinamica}
The previous contest treats the prize as the revenue of a single year. In a game as a service, however, whoever reaches the top spots usually keeps them and collects revenue for several years. To incorporate that feature we set up a repeated game that we call \emph{take down the king}. The king is the game that holds a place at the top of the ranking, and entrants compete to replace it and keep its future rents.

Suppose that whoever holds a top spot keeps it from one year to the next with probability $s$, and that future rents are discounted with a factor $\delta$. The value of getting there is then $V\cdot M$, with
\begin{equation}M=\sum_{t\geq0}(\delta s)^t=\frac{1}{1-\delta s}.\end{equation}
The probability $s$ is the annual persistence measured in Section~\ref{sec:conc}. With $\delta=0.9$, a place in the GaaS top 10 is worth $M=<<M10>>$ years of rent, and one in the top 3, <<M3>>.

What happens to the contest when the prize becomes $VM$ depends on how the king's advantage evolves. If its mass $I$ grows in the same proportion as the prize, the contest is scale invariant. Relative dissipation does not change, but absolute spending is multiplied by $M$, and entrants spend each year about <<SPEND_SCALED>> times the segment's annual rent. This helps to understand why a single attempt costs hundreds of millions of dollars. If instead the king's advantage is its current community and does not grow with the prize, the relative barrier shrinks. Entrants would then spend <<DYN_SPEND>> times $V$, <<DYN_SHARE>> of the prize, and each would expect a profit of <<DYN_PROFIT>> of $V$.

The king, for its part, can move before the entrants. Suppose that before they decide it invests an amount $y$ in defence (new content, events, updates) that adds to its mass, so that $I$ becomes $I+y$. This is the logic of investment to deter entry of Dixit~\cite{dixit80} and of the persistence of monopoly of Gilbert and Newbery~\cite{gn}. The king chooses $y$ to maximise $VM\,(I+y)/S(I+y)-y$, where $S(I+y)$ is the total mass that results from the entrants' equilibrium given its defence. With the observed advantage, the optimal defence is almost zero, because the king is already strong enough for entry not to threaten it. When the prize grows more than its advantage, however, defending pays. In that case the king spends <<DEF_SPEND>> times $V$, entrants' spending falls from <<DYN_SPEND>> to <<DYN_SPEND_DEF>> times $V$ and each one's profit falls from <<DYN_PROFIT>> to <<DYN_PROFIT_DEF>> of $V$. If entering also has a fixed cost larger than that margin, competing against a king that defends itself has a negative expected value, except for a clearly superior product.

Figure~\ref{fig:dyn} summarises the game. Each panel shows how entrants' spending and profit change as the value of the top spot $M$ increases, keeping the king's advantage fixed at the calibrated value. The point $M=1$ corresponds to the contest of the previous section, and the vertical line marks the value estimated for the top 10.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig16.png}\caption{Contest spending (left) and expected profit of each entrant (right) by the value of the top spot $M$, with $I/V=<<IV>>$ and about nine entrants. The blue line assumes a passive leader and the orange one a leader that invests to defend itself, whose defence spending appears as a dashed line.}\label{fig:dyn}\end{figure}

\subsection{Entry into niches}
Mid-sized studios rarely compete for the top spots, and their decision looks more like the choice of a niche. For that case we take as reference the horizontal differentiation model of Salop~\cite{salop}. With free entry, the number of games in a niche of demand $D$ is proportional to $\sqrt{D}$, so the elasticity of entry with respect to demand should be close to $0.5$. Across the <<NTAGS>> tags of Section~\ref{sec:congestion}, the regression of $\log$(launches) on $\log$(demand) gives an elasticity of <<SALOP>> (standard error <<SALOP_SE>>). Entry does not respond to the size of the niche, and the coefficient of survival on the logarithm of congestion is <<CONG_COEF>> percentage points (standard error <<CONG_SE>>). There is excess entry in the niches too, and it is concentrated in the smallest ones and those cheapest to produce.

\subsection{Expected return of a project}\label{sec:h4}
Finally, the model can be reduced to the calculation a publisher would make for a specific project. If the project succeeds with probability $p$ and generates a value $V$, and if it loses $L$ when it fails, including the development cost, its expected value is $E[\Pi]=pV-(1-p)L$. The investment pays when $V$ exceeds the threshold $V^*=(1-p)L/p$. Table~\ref{tab:h4} computes that threshold for three definitions of success, taking as $L$ the \$200 million loss that Warner Bros. recorded for \emph{Suicide Squad}~\cite{wb}.
\begin{table}[H]\centering\small\begin{tabular}{@{}p{8.2cm}rr@{}}\toprule
Definition of success & $p$ & $V^*$ \\\midrule
Large GaaS launch that still has 10,000 players after a year & <<PBIG10K>> & \$<<V_BIG10K>> M \\
Large GaaS launch that keeps half of its peak after a year & <<PBIGHALF>> & \$<<V_BIGHALF>> M \\
Any GaaS launch that still has 1,000 players after a year & <<PALL>> & \$<<V_ALL>> billion \\\bottomrule
\end{tabular}\caption{Value of success needed for the investment to pay. In the first two rows the probability is conditional on having achieved a large launch, so it is an upper bound for an AAA project.}\label{tab:h4}\end{table}
\noindent For an AAA project that achieves a large launch, a success of a few hundred million dollars is enough, a plausible figure for a game that collects revenue for several years. With the probability of a typical launch, by contrast, a success of \$<<V_ALL>> billion would be needed, more than all of Electronic Arts' annual live-services revenue (\$5,461 million in fiscal year 2025). The bet is reasonable only if the publisher expects to be among the few launches that gain traction.

\section{Testing the mechanisms}\label{sec:mecanismos}
\subsection{Leaders' reaction to entry}\label{sec:defensa}
The model predicts that, with the advantage they currently have, established games do not need to react to each entrant. To test it we use the history of official announcements of the 1,200 most played games, which we take as a measure of their investment in content. For each large launch we compare the ten established games most similar to the entrant with unrelated large games. In months $-1$ and $0$, the established games facing a GaaS launch publish <<DEF0>> extra announcements per month, with a 95\,\% confidence interval from <<DEF0_LO>> to <<DEF0_HI>> and over a base of <<DEFBASE>>. In months 1 to 3 the difference is <<DEFPOST>> (interval from <<DEFPOST_LO>> to <<DEFPOST_HI>>). Neither is different from zero. The leaders that do accelerate their schedule, <<DEFSHARE>> of the cases, lose <<DEFEFF>> points fewer players (standard error <<DEFEFF_SE>>), although that association may reflect schedules planned in advance.

\subsection{Origin of persistence}\label{sec:oligopolio}
The persistence of leaders can have three origins. With network externalities, the value of a game increases with the number of people who play it. With switching costs, leaving it means losing the accumulated progress and the relationships within the game. With economies of scale in content production, large games can be updated at a lower cost per player. If any of these mechanisms dominates, the market behaves like a demand-side natural oligopoly, and Table~\ref{tab:olig} tests four of its observable implications.
\begin{table}[H]\centering\small\begin{tabular}{@{}>{\raggedright\arraybackslash}p{4.6cm}>{\raggedright\arraybackslash}p{5.4cm}>{\raggedright\arraybackslash}p{4.2cm}@{}}\toprule
Implication & Result & Reading \\\midrule
Leaders persist & First place, <<PERS1>> GaaS against <<PERS1N>> in the rest; top 3, <<PERS3>> against <<PERS3N>> & Holds and sets GaaS apart \\
Large games grow more (deviation from Gibrat's law~\cite{sutton}) & Slope of growth on size of <<GIB_LS>> for GaaS and <<GIB_NO>> for the rest (interaction $p=<<GIB_INT_P>>$) & There is a size advantage, but also outside GaaS \\
Each subgenre has an owner & Relation between the HHI of each tag and the weight of online games, <<TC_COEF>> ($p=<<TC_P>>$, <<TC_N>> tags) & Does not hold \\
Scale in content & Elasticity of announcements to size of <<CS_LS>> for GaaS and <<CS_NO>> for the rest, with <<CS_LEVEL>> times more announcements for GaaS & Holds for all games \\\bottomrule
\end{tabular}\caption{Observable implications of a demand-side natural oligopoly.}\label{tab:olig}\end{table}
\noindent Of the four implications, only the persistence of the leader sets games as a service apart. The size advantage also appears outside the segment, and subgenres do not have a clear owner. Both network externalities and switching costs predict that persistence, and with data aggregated by game it is not possible to separate them.

\section{Robustness}\label{sec:robustez}
\paragraph{Classification.} With the algorithmic classification, the GaaS mass also grows and its share also falls (Table~\ref{tab:defs}). The Cox model gives a hazard ratio of <<COXA>> (interval from <<COXA_LO>> to <<COXA_HI>>), against <<COXC>> with the manual list. An operational version, which adds the games that publish at least two announcements per month, is the one that shows the smallest drop in share.
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrrrr@{}}\toprule
LS definition & Players 2018 (M) & Players 2026 (M) & Share 2018 & Share 2026 & Pre-2018 \\\midrule
<<TAB_DEFS>>\bottomrule\end{tabular}\caption{GaaS player mass by the definition used.}\label{tab:defs}\end{table}
\paragraph{Thresholds.} We tried thresholds of 500, 1,000 and 2,500 players and the 95th and 99th percentiles, and declines of 10, 20 and 30\,\% as the definition of failure. In every combination the survival of GaaS exceeds that of non-GaaS online games, by between <<GAP_LO>> and <<GAP_HI>> points with the manual list and between <<GAPA_LO>> and <<GAPA_HI>> with the algorithmic one (Appendix~\ref{app:grid}).
\paragraph{Life cycles without thresholds.} To avoid depending on any threshold, we cluster with $k$-means the normalised trajectories of the first two years of <<ARCH_N>> launches with traction. The silhouette coefficient~\cite{rousseeuw} selects <<ARCH_K>> archetypes, a plateau and two forms of immediate decline (Figure~\ref{fig:arch}). The 20\,\% rule reproduces that partition, since <<ARCH_PL_ALIVE>> of the plateau games are alive after a year according to that rule, and the plateau gathers <<ARCH_PL_LS>> of GaaS launches against <<ARCH_PL_NO>> of the others.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figs_en/fig13.png}\caption{Life-cycle archetypes, $k$-means centroids. Launches 2018--2024 with a base of at least 1,000 players.}\label{fig:arch}\end{figure}
\paragraph{Event-study design.} A simple version, with the 25 most similar rivals and an unmatched control, gives a similar loss in the same month (<<RIV25>> per 100, $p=<<RIV25_P>>$), but carries a pre-trend that matching corrects. A staggered difference-in-differences estimator~\cite{cs} cannot be applied directly, because the same rival receives several launches. A drop of the rivals in the month before launch persists, consistent with the anticipation generated by open betas and marketing campaigns.
\paragraph{Early prediction.} A model that uses the first three months to predict survival after a year reaches an out-of-sample AUC of <<EW_AUC>>, the same as the simple rule of dividing the players of month 2 by the initial peak (<<EW_NAIVE>>). With monthly data there is no more information than that.

\section{Conclusion}\label{sec:conclusion}
This paper started from a simple question, why publishers keep investing in games as a service in an increasingly competitive market. The Steam data describe a market in which total attention grows little with each launch, since about <<SUB>> of every 100 players of a new game come from other games, and in which whoever reaches the top spots tends to stay. In that context entry doubled without any improvement in the success rate of each attempt.

The model shows that this combination does not require assuming that publishers are mistaken. The prize for getting there is a rent of several years, about <<M10>> years of revenue for a place in the top 10, and a launch that gains traction has a sizeable probability of reaching it, since <<PTOP10>> of large GaaS launches reached the top 10 in their first two years. For each publisher, then, entering is reasonable. The problem appears in the aggregate. Calibrated with the data, the contest against established games leaves each entrant an expected profit of almost zero, and as many games are launched in small niches as in large ones. That said, the bet only pays for those who expect to be well above the base rate, which suggests that entrants are selected or that they are overconfident about their chances.

The results have limits worth keeping in mind. They measure activity on Steam, that is, on PC, and leave out consoles, mobile and other stores, where Fortnite, League of Legends or Valorant are. They are monthly flows aggregated by game and not trajectories of people, so the substitution results should be read as robust associations rather than as causal effects. Some removed games are also missing, so success rates are an upper bound, and the financial calibrations rely on public figures from a few cases. Three extensions would strengthen the analysis. With cost and revenue data by title the model could be estimated instead of calibrated, with individual player data at weekly frequency the movements between games could be followed, and a more complete source of removed games would sharpen the success rates.

\clearpage
\begin{thebibliography}{99}\small
\bibitem{adh} Abadie, A., Diamond, A. and Hainmueller, J. (2010). Synthetic control methods for comparative case studies. \emph{Journal of the American Statistical Association}, 105(490), 493--505.
\bibitem{cs} Callaway, B. and Sant'Anna, P.~H.~C. (2021). Difference-in-differences with multiple time periods. \emph{Journal of Econometrics}, 225(2), 200--230.
\bibitem{cengiz} Cengiz, D., Dube, A., Lindner, A. and Zipperer, B. (2019). The effect of minimum wages on low-wage jobs. \emph{Quarterly Journal of Economics}, 134(3), 1405--1454.
\bibitem{stl} Cleveland, R.~B., Cleveland, W.~S., McRae, J.~E. and Terpenning, I. (1990). STL: A seasonal-trend decomposition procedure based on loess. \emph{Journal of Official Statistics}, 6(1), 3--73.
\bibitem{cox} Cox, D.~R. (1972). Regression models and life-tables. \emph{Journal of the Royal Statistical Society B}, 34(2), 187--220.
\bibitem{dixit80} Dixit, A. (1980). The role of investment in entry-deterrence. \emph{Economic Journal}, 90(357), 95--106.
\bibitem{ea} Electronic Arts (2025). Form 10-K, fiscal year 2025. \url{https://www.sec.gov/Archives/edgar/data/712515/000071251525000022/ea-20250331.htm}.
\bibitem{gn} Gilbert, R.~J. and Newbery, D.~M.~G. (1982). Preemptive patenting and the persistence of monopoly. \emph{American Economic Review}, 72(3), 514--526.
\bibitem{ht} Horvitz, D.~G. and Thompson, D.~J. (1952). A generalization of sampling without replacement from a finite universe. \emph{Journal of the American Statistical Association}, 47(260), 663--685.
\bibitem{km} Kaplan, E.~L. and Meier, P. (1958). Nonparametric estimation from incomplete observations. \emph{Journal of the American Statistical Association}, 53(282), 457--481.
\bibitem{ks} Katz, M.~L. and Shapiro, C. (1985). Network externalities, competition, and compatibility. \emph{American Economic Review}, 75(3), 424--440.
\bibitem{klemperer} Klemperer, P. (1987). Markets with consumer switching costs. \emph{Quarterly Journal of Economics}, 102(2), 375--394.
\bibitem{konrad} Konrad, K.~A. (2009). \emph{Strategy and Dynamics in Contests}. Oxford University Press.
\bibitem{mw} Mankiw, N.~G. and Whinston, M.~D. (1986). Free entry and social inefficiency. \emph{RAND Journal of Economics}, 17(1), 48--58.
\bibitem{neyman} Neyman, J. (1934). On the two different aspects of the representative method. \emph{Journal of the Royal Statistical Society}, 97(4), 558--625.
\bibitem{rosen} Rosen, S. (1981). The economics of superstars. \emph{American Economic Review}, 71(5), 845--858.
\bibitem{rousseeuw} Rousseeuw, P.~J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. \emph{Journal of Computational and Applied Mathematics}, 20, 53--65.
\bibitem{salop} Salop, S.~C. (1979). Monopolistic competition with outside goods. \emph{Bell Journal of Economics}, 10(1), 141--156.
\bibitem{sutton} Sutton, J. (1997). Gibrat's legacy. \emph{Journal of Economic Literature}, 35(1), 40--59.
\bibitem{tt} Take-Two Interactive (2025). Fourth quarter and fiscal year 2025 results. \url{https://www.businesswire.com/news/home/20250515273132/en}.
\bibitem{tullock} Tullock, G. (1980). Efficient rent seeking. In J.~M. Buchanan, R.~D. Tollison and G. Tullock (eds.), \emph{Toward a Theory of the Rent-Seeking Society}, 97--112. Texas A\&M University Press.
\bibitem{vgc} Video Games Chronicle (2024). Coverage of the closure of Firewalk Studios and cost estimates for \emph{Concord} (not confirmed by Sony). \url{https://videogameschronicle.com/news/firewalk-posts-farewell-message-as-cost-of-sonys-concord-deal-reportedly-revealed}.
\bibitem{wb} Warner Bros. Discovery (2024). First quarter 2024 results: \$200 million impairment associated with \emph{Suicide Squad: Kill the Justice League}. Coverage: \url{https://gamingbolt.com/suicide-squad-kill-the-justice-league-contributes-to-200-million-impact-on-warner-bros-revenue}.
\end{thebibliography}

\clearpage
\appendix
\section{Data}\label{app:datos}
\begin{table}[H]\centering\small\begin{tabular}{@{}p{3.2cm}p{5.4cm}p{5.6cm}@{}}\toprule
Source & Provides & Limits \\\midrule
SteamCharts (\url{https://steamcharts.com}) & Monthly average and peak players per game since July 2012 & Third-party site, no data for games with almost no players (error 500) \\
Steam store search & Catalogue of <<FRAMEN>> games, with date, price, reviews and main tags & Excludes removed games and shows the version 1.0 date \\
Store dump (FronkonGames, Hugging Face, cc-by-4.0) & Categories, genres and descriptions of 124,146 games, including removed ones & Snapshot of 8 November 2026 \\
Steam news API & Official developer announcements & Measures the number of announcements, not the size of the content \\\bottomrule
\end{tabular}\caption{Sources. The history was downloaded on 23 and 24 November 2026.}\end{table}
\noindent\textbf{Gaps.} SteamCharts pages with error 500 are deterministic and correspond to games with almost zero players. Every game with a peak of at least 1,000 players has data, so the gaps do not affect the measurement of the mass.

\noindent\textbf{Sampling design.} The launch sample was stratified by number of reviews (Table~\ref{tab:estratos}). Inverse-probability weighting is unbiased under any stratification, and the choice of strata affects only precision. With the observed variance of the traction rate, the allocation used has <<NEY_ACT>> times the variance of the optimal Neyman allocation~\cite{neyman}, against <<NEY_PROP>> times that of proportional sampling.
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrr@{}}\toprule
Stratum (2018--2025 launches) & Population & Sample & $p$ \\\midrule
<<TAB_STRATA>>\bottomrule\end{tabular}\caption{Strata of the launch sample. It includes <<NSUPP>> early-access games released in 2018--2025 whose version 1.0 came later.}\label{tab:estratos}\end{table}

\section{Algorithmic classification}\label{app:clasif}
The algorithmic classification evaluates every game with the same rule and uses only information available at launch. It considers five features.
\begin{enumerate}[label=(\roman*)]
\item Whether the game is online, according to its online-play categories or its service tags.
\item Whether it is free to play.
\item Whether it has in-game purchases.
\item Whether any of its seven main tags corresponds to a service genre (MMO, \emph{battle royale}, \emph{hero}, \emph{extraction} or \emph{looter shooter}, MOBA, PvP, competitive or collectible cards).
\item Whether its description mentions seasons, battle pass, roadmap, regular updates, limited-time events, ranked matches or cosmetics.
\end{enumerate}
A game is GaaS if it is online, if it is free to play or has purchases, and if it also has a service tag or description. Against the manual list, on the <<NREV>> reviewed games, the precision is <<PREC>> and the recall <<REC>>. The rule is conservative with paid games operated as a service. The operational version adds the games that publish at least two official announcements per month in their first two years. We do not use it in the survival analyses, because games that die stop publishing and the definition would be contaminated by the outcome.

\section{Supplementary tables}\label{app:tablas}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrr@{}}\toprule
Group of launches & Events & Loss per 100 & 95\,\% CI \\\midrule
<<TAB_HET>>\bottomrule\end{tabular}\caption{Players the rest of Steam loses in three months for every 100 the new game gains. Mid-sized groups and those that keep their audience have intervals too wide to interpret.}\label{tab:het}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrrrr@{}}\toprule
Tag & Congestion & Launch./year & Demand (thousands) & Alive after a year & Pre-2018 \\\midrule
<<TAB_CONG>>\bottomrule\end{tabular}\caption{Most and least congested Steam tags. Congestion is the number of launches per year for every 1,000 players, and the Pre-2018 column gives the share of demand in games from before 2018.}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrr@{}}\toprule
LS definition & Hazard ratio & 95\,\% CI & $p$ \\\midrule
<<TAB_COX>>\bottomrule\end{tabular}\caption{Weighted Cox model for launches with traction ($n=<<COX_N>>$), with controls for the logarithm of the base, online, free to play and year.}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}lrrrr@{}}\toprule
 & LS & Rest of Steam & Tenure (years) & $M$ \\\midrule
<<TAB_PERS>>\bottomrule\end{tabular}\caption{Probability of staying in the top a year later, expected tenure $1/(1-s)$ and value of the top spot $M$ with $\delta=0.9$.}\end{table}
\begin{table}[H]\centering\small\begin{tabular}{@{}>{\raggedright\arraybackslash}p{5.4cm}rrrrr@{}}\toprule
Archetype & $n$ & All & LS manual & LS algor. & Non-LS \\\midrule
<<TAB_ARCH>>\bottomrule\end{tabular}\caption{Distribution of launches by life-cycle archetype.}\end{table}

\section{Robustness matrix}\label{app:grid}
{\scriptsize\setlength{\tabcolsep}{2.5pt}\begin{longtable}{@{}lllrrrrrr@{}}\toprule Threshold & Definition & Group & With traction & Traction & Alive after a year & $S_{12}$ (10\,\%) & $S_{12}$ (20\,\%) & $S_{12}$ (30\,\%) \\\midrule\endhead
<<TAB_GRID>>\bottomrule\caption{Traction, survival after a year and 12-month Kaplan--Meier survival among those that gained traction, by threshold, definition and failure event.}\end{longtable}}

\section{Reproducibility}
The code is in the \texttt{live-service-paradox/} folder. The command \texttt{python run\_all.py} redoes the analysis, the figures and this document from the downloaded data, and \texttt{python run\_all.py -{}-collect} downloads them again. Dependencies are listed in \texttt{requirements.txt}.
\end{document}
"""


def main() -> None:
    N = collect("en")
    out = ROOT / "reports" / "latex" / "paper_en.tex"
    out.write_text(re.sub(r"\bLS\b", "GaaS", fill(TEMPLATE, N)), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
