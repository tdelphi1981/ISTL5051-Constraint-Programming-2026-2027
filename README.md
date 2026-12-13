# ISTL5051 Constraint Programming — 2026-2027

**Modeling and solving combinatorial problems with OR-Tools, Gurobi and MiniZinc**

Karadeniz Technical University | Faculty of Science, Department of Computer Science | 2026-2027 Fall Semester

Instructor: Assoc. Prof. Tolga Berber

Materials are added every week. Each week's first release is pinned by a `weekNN` tag. Later corrections are committed to the main branch as `Correction:` commits; always use the main branch for the latest materials.

## Weekly Plan

| Week | Topic | Lecture Notes | Slides | Lab | Code |
|---|---|---|---|---|---|
| 1 | Constraint Satisfaction Problems: A Formal Definition | [PDF](lecture-notes/Week01_Constraint_Satisfaction_Problems.pdf) | [Slides](slides/Week01_Constraint_Satisfaction_Problems.pdf) | [Lab](labs/Lab01_Constraint_Satisfaction_Problems.pdf) | [Code](kod_ornekleri/hafta01) |
| 2 | Constraint Propagation | [PDF](lecture-notes/Week02_Constraint_Propagation.pdf) | [Slides](slides/Week02_Constraint_Propagation.pdf) | [Lab](labs/Lab02_Constraint_Propagation.pdf) | [Code](kod_ornekleri/hafta02) |
| 3 | Search I: Systematic Search | [PDF](lecture-notes/Week03_Search_I.pdf) | [Slides](slides/Week03_Search_I.pdf) | [Lab](labs/Lab03_Search_I.pdf) | [Code](kod_ornekleri/hafta03) |
| 4 | Search II: Local Search, Restarts and Learning | [PDF](lecture-notes/Week04_Search_II.pdf) | [Slides](slides/Week04_Search_II.pdf) | [Lab](labs/Lab04_Search_II.pdf) | [Code](kod_ornekleri/hafta04) |
| 5 | Tractable Structure and Symmetry | [PDF](lecture-notes/Week05_Tractable_Structure_and_Symmetry.pdf) | [Slides](slides/Week05_Tractable_Structure_and_Symmetry.pdf) | [Lab](labs/Lab05_Tractable_Structure_and_Symmetry.pdf) | [Code](kod_ornekleri/hafta05) |
| 6 | Modeling Languages I: MiniZinc and Solver Independence | [PDF](lecture-notes/Week06_Modeling_Languages_I.pdf) | [Slides](slides/Week06_Modeling_Languages_I.pdf) | [Lab](labs/Lab06_Modeling_Languages_I.pdf) | [Code](kod_ornekleri/hafta06) |
| 7 | Modeling Languages II: The Mathematical Programming View | [PDF](lecture-notes/Week07_Modeling_Languages_II.pdf) | [Slides](slides/Week07_Modeling_Languages_II.pdf) | [Lab](labs/Lab07_Modeling_Languages_II.pdf) | [Code](kod_ornekleri/hafta07) |
| 8 | Soft Constraints and Optimization | [PDF](lecture-notes/Week08_Soft_Constraints_and_Optimization.pdf) | [Slides](slides/Week08_Soft_Constraints_and_Optimization.pdf) | [Lab](labs/Lab08_Soft_Constraints_and_Optimization.pdf) | [Code](kod_ornekleri/hafta08) |
| 10 | Duality, Shadow Prices and What-If Analysis | [PDF](lecture-notes/Week10_Duality_Shadow_Prices_and_What_If_Analysis.pdf) | [Slides](slides/Week10_Duality_Shadow_Prices_and_What_If_Analysis.pdf) | [Lab](labs/Lab10_Duality_Shadow_Prices_and_What_If_Analysis.pdf) | [Code](kod_ornekleri/hafta10) |
| 11 | Constraint-Based Scheduling I | [PDF](lecture-notes/Week11_Constraint_Based_Scheduling_I.pdf) | [Slides](slides/Week11_Constraint_Based_Scheduling_I.pdf) | [Lab](labs/Lab11_Constraint_Based_Scheduling_I.pdf) | [Code](kod_ornekleri/hafta11) |
| 12 | Scheduling and Planning II: Timetabling, Rostering and Hybrids | [PDF](lecture-notes/Week12_Scheduling_and_Planning_II.pdf) | [Slides](slides/Week12_Scheduling_and_Planning_II.pdf) | [Lab](labs/Lab12_Scheduling_and_Planning_II.pdf) | [Code](kod_ornekleri/hafta12) |
| 13 | Midterm 2 Review | [PDF](lecture-notes/Week13_Midterm_2_Review.pdf) | — | — | — |

## Folders

| Folder | Contents |
|---|---|
| `lecture-notes/` | Weekly chapters of the course book |
| `slides/` | Weekly lecture slides |
| `labs/` | Lab sheets |
| `kod_ornekleri/` | Working code examples used in the notes and lab sheets; each week's `README.md` gives the run instructions |

## Running the Code Examples

All examples use Python 3.12. Each week's `README.md` assumes a shared virtual environment at `kod_ornekleri/.venv`. Create it once:

```bash
cd kod_ornekleri
python3.12 -m venv .venv
.venv/bin/python -m pip install -r hafta01/requirements.txt
```

On Windows, use `py -3.12 -m venv .venv` and `.venv\Scripts\python` instead of `.venv/bin/python`.

```bash
# Week 1: run the tests and one model
cd kod_ornekleri/hafta01
../.venv/bin/python -m pytest -q
../.venv/bin/python modeller/nqueens.py
```

Weeks 1–3 use only OR-Tools CP-SAT. MiniZinc and Gurobi enter in later weeks; Gurobi needs a free academic license from gurobi.com.

## License

These materials are prepared for academic use. See [LICENSE](LICENSE) for details.
