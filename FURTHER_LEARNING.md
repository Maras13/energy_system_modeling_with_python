# Further learning: videos, notebooks and literature that fit this course

## Data Science for Energy System Modelling (Fabian Neumann, TU Berlin)

Fabian Neumann is one of the core developers of PyPSA and teaches this course at TU Berlin. His
lectures and workshops are recorded on [YouTube](https://www.youtube.com/@fabianneumann5386)
([full playlist](https://www.youtube.com/playlist?list=PL9_USGH2eQENhhCH9md2bJDNKPTIISWgd)); slides
and notebooks are on the [course website](https://fneum.github.io/data-science-for-esm/). The website
content is licensed CC-BY 4.0 — credit Fabian Neumann if you reuse it.

Use it as **optional parallel viewing**: watch the matching video before or after a lesson here for a
second explanation from a different angle. This course stays the main thread — it adds the
foundations, the Croatian / South-East European case study, exercises with answer keys and the
portfolio projects.

| Our module / lesson | Matching video | Material |
|---|---|---|
| Course start (`COURSE_PLAN.md`) | [Lecture 1: Introduction](https://www.youtube.com/watch?v=BqvbdtDrW7g) | [slides](https://tubcloud.tu-berlin.de/s/diLaa3AwXjgXWLs/download/lecture-1-introduction-compressed.pdf) |
| M1 refresher (optional with a strong Python background) | [Workshop 1: Python](https://www.youtube.com/watch?v=OkzxPgRtlFs), [Workshop 2: NumPy & Matplotlib](https://www.youtube.com/watch?v=0QgRh_GT8v0) | [Python](https://fneum.github.io/data-science-for-esm/dsesm/workshop-python), [NumPy](https://fneum.github.io/data-science-for-esm/dsesm/workshop-numpy) |
| M1.1 energy time series, M1.5 visualisation | [Lecture 2: Time Series](https://www.youtube.com/watch?v=c1HyDcuD2zM), [Workshop 3: Pandas](https://www.youtube.com/watch?v=rI27Xm_ny10) | [slides](https://tubcloud.tu-berlin.de/s/KnjBiQe6dxQ9Pnm/download/lecture-2-time-series-analysis.pdf), [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-pandas) |
| M1.4 generation and weather — an extension: spatial renewable potentials with Atlite | [Lecture 3: Wind and Solar Potentials](https://www.youtube.com/watch?v=Fw7-qw5tVeM), [Workshop 4: Geopandas & Cartopy](https://www.youtube.com/watch?v=MWS4T0IJDH4), [Workshop 5: Atlite & Rasterio](https://www.youtube.com/watch?v=6Z4NSBnc0V4) | [slides](https://tubcloud.tu-berlin.de/s/RqCWfZYmj5qAYzm/download/lecture-3-wind-solar-potentials.pdf), [Geopandas](https://fneum.github.io/data-science-for-esm/dsesm/workshop-geopandas), [Atlite](https://fneum.github.io/data-science-for-esm/dsesm/workshop-atlite) |
| M1.2 first PyPSA network | [Workshop 9: PyPSA Introduction](https://www.youtube.com/watch?v=ORZgewOo1Ro) | [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-pypsa) |
| Maths-2/3, Module 03 lessons 2–4 (LP, duality, Linopy) | [Lecture 6: Optimisation](https://www.youtube.com/watch?v=Lff_27pe-AI), [Workshop 8: Linopy](https://www.youtube.com/watch?v=a0IAUh6Q63k) | [slides](https://tubcloud.tu-berlin.de/s/RtNH4T6CNBxtWYf/download/lecture-6-optimisation.pdf), [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-linopy) |
| Module 03 lesson 3 (battery storage) and lesson 7 (reservoirs and pumped hydro — central for Croatia) | [Lecture 4: Storage and Hydroelectricity](https://www.youtube.com/watch?v=y4DjvWReF0k), [Workshop 6: Pysheds](https://www.youtube.com/watch?v=FIQElJjxhT8) | [slides](https://tubcloud.tu-berlin.de/s/tSJkmEYmYoYWtKH/download/lecture-4-storage-hydro.pdf), [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-pysheds) |
| EE foundations track, Module 04 power flow | [Lecture 5: Networks](https://www.youtube.com/watch?v=O1FzQlvebdw), [Workshop 7: NetworkX](https://www.youtube.com/watch?v=4Qiq0ZV2lVc) | [slides](https://tubcloud.tu-berlin.de/s/ZTFNnRzb6z9Ls5y/download/lecture-5-transmission-networks.pdf), [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-networkx) |
| Module 05 system expansion | [Lecture 7: Capacity Expansion Planning](https://www.youtube.com/watch?v=pgRpocCxlFI), [Workshop 11: PyPSA Capacity Expansion](https://www.youtube.com/watch?v=gxfluCutxgY) | [slides](https://tubcloud.tu-berlin.de/s/jeQoBQQJ6woqHEJ/download/lecture-7-capacity-expansion.pdf), [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-pypsa-cem) |
| Beyond this course: sector coupling (hydrogen, heat pumps, electric vehicles) | [Lecture 8: Sector-Coupling](https://www.youtube.com/watch?v=KSnIcPyuQT8), [Workshop 12: PyPSA Sector-Coupling](https://www.youtube.com/watch?v=CRZ3OvZCh48) | [slides](https://tubcloud.tu-berlin.de/s/DrqizXcE7GzCoHP/download/lecture-8-sector-coupling.pdf), [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-pypsa-sector-coupling) |
| Portfolio projects: dashboards for your results | [Workshop 13: Interactive Visualisation](https://www.youtube.com/watch?v=vXpWp8P-fn8) | [notebook](https://fneum.github.io/data-science-for-esm/dsesm/workshop-interactive-visualisation) |

**Package versions.** His notebooks follow his own course environment, which may use newer versions
than this course's `requirements.txt` (for example PyPSA above 1.2.4). If a call from his notebooks
fails here, check the PyPSA release notes — small API differences between versions are normal, and
the concepts carry over unchanged.

## Literature: papers and books that fit this course

A reading list collected for this course, mapped to the lessons where each item helps. Read the abstract and
introduction first; the lessons point out which results they reproduce or test on the Croatian model.

| Reference | What it is | Read with |
|---|---|---|
| Herbst et al. (2012), “Introduction to energy systems modelling”, *Swiss Journal of Economics and Statistics* 148(2), 111–135 | An overview of the main families of energy models and what each is used for | Course start, Module 05 lessons 1 and 7 (bottom-up against top-down demand models) |
| Babatunde, Munda and Hamam (2020), “Power system flexibility: A review”, *Energy Reports* 6, 101–106, [doi:10.1016/j.egyr.2019.11.048](https://doi.org/10.1016/j.egyr.2019.11.048) | Review of the sources of flexibility and how to measure it | Module 03 lessons 3, 7, 8; Module 04 lesson 8 |
| Mitali, Dhinakaran and Mohamad (2022), “Energy storage systems: a review”, *Energy Storage and Saving* 1(3), 166–216, [doi:10.1016/j.enss.2022.07.002](https://doi.org/10.1016/j.enss.2022.07.002) | Review of storage technologies | Module 03 lessons 3 and 7, Module 05 lesson 3 |
| Eicke and Schittekatte (2022), “Fighting the wrong battle? A critical assessment of arguments against nodal electricity prices in the European debate”, *Energy Policy* 170, 113220, [doi:10.1016/j.enpol.2022.113220](https://doi.org/10.1016/j.enpol.2022.113220) | Groups six European objections to nodal pricing (market power, flexibility, liquidity, investment risk, complexity, politics) and assesses each | Module 04 lessons 4 and 5 |
| Löffler et al. (2017), “Designing a Model for the Global Energy System — GENeSYS-MOD: An Application of the Open-Source Energy Modeling System (OSeMOSYS)”, *Energies* 10(10), 1468, [doi:10.3390/en10101468](https://doi.org/10.3390/en10101468) | How a large open capacity-expansion model is built | Module 05 lessons 2 and 5, final project |
| Hainsch et al. (2021), “Emission Pathways Towards a Low-Carbon Energy System for Europe: A Model-Based Analysis of Decarbonization Scenarios”, *The Energy Journal* 42(5), 41–66, [doi:10.5547/01956574.42.5.khai](https://doi.org/10.5547/01956574.42.5.khai) | GENeSYS-MOD pathways to 2050 for European countries and regions under different ways of sharing a carbon budget | Module 05 lesson 5, Module 07 lesson 2, final project |
| Löffler et al. (2019), “Modeling the low-carbon transition of the European energy system — A quantitative assessment of the stranded assets problem”, *Energy Strategy Reviews* 26, 100422, [doi:10.1016/j.esr.2019.100422](https://doi.org/10.1016/j.esr.2019.100422) | Limited foresight in GENeSYS-MOD and the fossil capacity it strands, against a perfect-foresight baseline | Module 03 lesson 9 (limited foresight), Module 05 lesson 5 |
| Jacobson (2020), *100% Clean, Renewable Energy and Storage for Everything*, Cambridge University Press, [doi:10.1017/9781108786713](https://doi.org/10.1017/9781108786713) | The case for an all wind-water-solar system | Module 05 lesson 6, Module 07 lesson 2; a position that is debated, so compare it with what your own model needs at very deep cuts |
| Göke and Kendziorski (2022), “Adequacy of time-series reduction for renewable energy systems”, *Energy* 238, 121701, [doi:10.1016/j.energy.2021.121701](https://doi.org/10.1016/j.energy.2021.121701) ([preprint](https://arxiv.org/abs/2101.06221)) | Compares reduced time series in a capacity-expansion model by loss of load and cost: a chronological sequence with re-scaled steps against grouped periods | Module 07 lesson 3 (core reading) |
| European Commission, [Energy Efficiency Directive](https://energy.ec.europa.eu/topics/energy-efficiency/energy-efficiency-targets-directive-and-rules/energy-efficiency-directive_en) (Directive (EU) 2023/1791) | The EU's 2030 target for final energy consumption, the yearly energy-savings obligation and the energy efficiency first principle | Module 05 lesson 7 |
| IREES, [Energy management and energy system models](https://irees.de/en/energy-management-and-energy-system-models-en/) | The research unit of Herbst et al.'s institute: projects on energy efficiency first, district heating and industrial heat, and its [publications](https://irees.de/en/publications/) | Module 05 lesson 7, final project (a demand-side question) |

### Books on optimisation

Checked in December 2026 against the publishers' pages. The first is a general textbook you can use
throughout the course; the others are collections of case studies, useful for project ideas. Only the
Hillier and Lieberman book is cited in a lesson (the [project-management lecture](08_final_project/01_project_management.ipynb));
the others are further reading.

| Reference | What it is | Read with |
|---|---|---|
| Hillier and Lieberman (2021), *Introduction to Operations Research*, 11th ed., McGraw-Hill, ISBN 978-1-259-87299-0 | The standard first textbook on optimisation: linear programming and the simplex method, duality, LP under uncertainty, integer programming, networks, decision analysis. Not about energy, but every energy optimisation model rests on it. Also on the reading list of [Modelling Energy Systems](https://www.modelling-energy-systems.org/stable/reference/reading.html) | Maths-2 and Module 03 lessons 2–4 (chapters 3–6), Module 03 lesson 6 (chapter 12, integer programming), Module 07 lesson 1 (chapter 7), the project-management lecture (chapter 2, how an optimisation study is run) |
| Erdinç (2017), *Optimization in Renewable Energy Systems: Recent Perspectives*, Elsevier, ISBN 978-0-08-101041-9 | Eight chapters, each one optimisation problem: reserves from demand, bidding by renewable owners, the value of accurate forecasts, offshore transmission expansion, siting distributed generation, sizing stand-alone hybrid systems | Module 03 lesson 8, Module 06 lesson 5, Module 05 lesson 4 |
| Andiappan, Ng and Bandyopadhyay (eds.) (2023), *Optimization for Energy Systems and Supply Chains: Fundamentals and Applications*, CRC Press, ISBN 978-1-032-14621-8 | Three chapters on formulating energy models, then case studies built as LPs and MILPs: hydrogen networks, biodiesel supply chains, off-grid systems in Namibia, multi-objective network planning | Module 03 lessons 2 and 6, Module 07 lesson 2, final project (case-study ideas outside the power sector) |
| Chatterjee, Khosla, Kumar and Demir (eds.) (2025), *Optimization in Sustainable Energy: Methods and Applications*, Wiley-Scrivener, ISBN 978-1-394-24210-8, [doi:10.1002/9781394242139](https://onlinelibrary.wiley.com/doi/book/10.1002/9781394242139) | Multi-criteria decision-making for energy planning, multi-objective optimisation, smart grids, wind forecasting with Markov chains, machine learning | Module 07 lesson 2, Module 06 |
| Yao and Yao (2024), *Efficient Energy-Saving Control and Optimization for Multi-Unit Systems: A Guide for Electrical Engineers*, Springer, [doi:10.1007/978-981-97-4492-3](https://library.oapen.org/handle/20.500.12657/92366) (open access) | Running several units together (turbines in a hydropower plant, pumps in a pumping station) so that they use the least energy, with cases from hydropower and transmission to electric trains and central heating | Module 03 lesson 6 (which units to run), Module 05 lesson 7 (efficiency) |
| *Practical Examples of Energy Optimization Models* (2020), SpringerBriefs in Energy, Springer, ISBN 978-981-15-2199-7 | Six short case studies, mostly from Malaysian universities: forecasting solar radiation and a plant's energy use, a PV system's performance, the costs and benefits of a lighting retrofit | Module 06 lessons 1–2, Module 01 lesson 4, Module 05 lesson 7 |
| River Publishers, [Energy Management series](https://www.riverpublishers.com/bookspubseries.php?sn=Energy_Management) | A series for practitioners, including *Energy Project Financing*, *Guide to Energy Management*, *Commercial Energy Auditing Reference Handbook* and *Using Metering to Perform Energy Management* | The project-management lecture (financing and auditing), Module 05 lesson 1 |

The same reading list as Hillier and Lieberman also recommends Papavasiliou (2024), *Optimization Models
in Electricity Markets*, Cambridge University Press, ISBN 978-1-00-941661-0: electricity markets as
optimisation problems in the European setting. It fits Module 02 and Module 04 lessons 4–6.

The list also included the documentation of the Julia REPL ([docs.julialang.org](https://docs.julialang.org/en/v1/stdlib/REPL/)).
This course works in Python, so you need it only if you try one of the open models written in Julia.

## More open courses

The openmod initiative keeps a list of open energy-modelling courses with slides and videos:
[openmod learning materials](https://wiki.openmod-initiative.org/wiki/Learning_materials).
