# Smart marketplace

A local inventory dashboard for exploring tech products, saving favourites and monitoring catalogue availability.

## Start the website

Open Terminal (macOS/Linux) or PowerShell (Windows) in this project folder:

~~~bash
python3 -m pip install -r requirements.txt
python3 -m streamlit run streamlit_app.py
~~~

Open **http://127.0.0.1:8501**. You can also run the included
run_dashboard.ps1 launcher.

## Website features

- **Inventory overview** shows current availability, category mix and the most-stocked product in each category.
- **Browse products:** search names/descriptions/IDs, filter category and budget,
  include unavailable products, and sort by price or name.
- **Product details:** price, description, availability and quantity.
- **Saved products:** save and remove favourites across pages.
- **Catalogue insights:** category coverage, stock levels, low-stock alerts and
  exact duplicate-description checks.

Prices are in INR. The website's maximum-price filter is inclusive.
Saved products persist in the current browser connection; there is no account
or persistent shopping cart. The site is a local catalogue, with no payment flow.

## Data

The storefront uses the original **20 products in data/products_20.json**,
covering six categories. The repeated catalogues used by developer performance
tools are not displayed as separate retail products.

The sidebar identifies the sample catalogue and its INR currency.

The search and duplicate-checking implementations remain reusable Python code.
Existing CLI developer utilities and their recorded results remain available
through python -m marketplace --help; the website does not expose them.

## Checks

~~~powershell
python -m unittest discover -s tests -v
~~~

The tests cover query boundaries, saved-product behavior, category navigation,
product details, inventory totals and the underlying algorithm implementations.

## Main files

- streamlit_app.py: application entry point and navigation.
- app_pages/: overview, browsing, saved products and catalogue insights.
- marketplace/storefront.py: filtering and catalogue summaries.
- marketplace/dashboard.py: cached data and reusable product cards.
- data/products_20.json: storefront data source.
- assets/workspace.css: responsive dashboard styling.

## macOS Java Runtime message

This is a Python/Streamlit application and does **not** require Java to run.
The macOS message "Unable to locate a Java Runtime" is from a separate
command or application that attempted to launch Java; it is not the cause of
the Streamlit chart error. Start this project with the Python commands above.

If another tool you use genuinely requires Java, install a JDK separately.
For an Apple Silicon Mac with Homebrew:

~~~bash
brew install openjdk@21
sudo ln -sfn "$(brew --prefix)/opt/openjdk@21/libexec/openjdk.jdk" \
  /Library/Java/JavaVirtualMachines/openjdk-21.jdk
java -version
~~~

## Algorithm Engineering project sessions 1-18

The application includes a **Project sessions 1-12** page and a separate **Module 3 · Sessions 13-18** page, plus reproducible command-line runners aligned with the supplied KL project-based session plan.

### Module 1 — Sessions 1-6

1. Computational models and project baseline
2. Hardware performance bottlenecks
3. Amortised analysis of growing event storage
4. Expected complexity and fingerprints
5. Profiling-driven optimisation
6. Choosing a computational model

### Module 2 — Sessions 7-12

7. Range queries and lazy updates — Fenwick tree and lazy segment tree.
8. Persistent catalogue snapshots — path-copying persistent sum tree.
9. Suffix arrays and LCP — exact suffix-array reference and LCP; DC3 is provided as a guided construction trace, not falsely represented as the executed constructor.
10. Suffix automata — substring membership, suffix links and clone-state concepts.
11. Category tree queries and dynamic forests — executable heavy-light decomposition; link-cut operations are provided as a guided trace, not a full splay-based link-cut implementation.
12. Offline query processing — Mo's algorithm for range-distinct queries and square-root decomposition.

Run an individual session from the project root:

~~~bash
python -m marketplace session7
python -m marketplace session8
# ... through session12
~~~

### Module 3 — Sessions 13-18

13. Bloom filters for catalogue membership; scalable, counting and cuckoo variants are explained with guided traces.
14. HyperLogLog unique-visitor estimation.
15. Count-Min Sketch query-frequency estimates.
16. t-digest latency quantiles (empirical accuracy; no universal strict bound claimed).
17. Shingle Jaccard / MinHash-LSH concepts and SimHash; exact Jaccard verifies the implemented near-duplicate candidates.
18. Misra-Gries heavy-hitter candidates, checked against exact fixture frequencies.

The six sessions provide seeded fixtures, reference checks, memory/error evidence and `expected_vs_observed.json` artifacts. Standard-library implementations keep local macOS setup lightweight. Approximate methods are presented with their limitations rather than as exact results.

Run a session or complete module:

~~~bash
python -m marketplace session13
python -m marketplace module3
~~~

Run a complete module or all eighteen sessions:

~~~bash
python -m marketplace module1
python -m marketplace module2
python -m marketplace module3
python -m marketplace all-sessions
~~~

Each runner writes a reproducible `results.json` beneath `results/sessionNN/`. Session 1-6 outputs are retained. Session 7-12 add exact reference checks and explanatory complexity notes. For each session, retain the input fixture, expected/observed results and an individual explanation for assessment evidence.
