# Supplemental materials for the paper "Energy-Efficient Software Development: A Multi-dimensional Empirical Analysis of Stack Overflow"

Energy consumption of software applications has emerged as a critical concern for developers to contemplate in their daily development processes. Previous studies have surveyed a limited number of developers to understand their viewpoints on energy consumption. We complement these studies by analyzing a meticulously curated dataset of 1,193 Stack Overflow (SO) questions concerning energy consumption. These questions reflect real-world energy-related challenges practitioners face during development. To understand practitioners’ perceptions, we investigate the intentions behind these questions, semantic topics, and associated technologies (e.g., programming languages). Our results reveal that: (i) the most prevalent energy consumption topic is about balancing Positioning usage; (ii) efficiently handling data is particularly challenging, with these questions having the longest response times; (iii) practitioners primarily ask questions to understand a concept or API related to energy consumption; and (iv) practitioners are concerned about energy consumption across multiple levels—hardware, operating systems, and programming languages—during energy efficient software development. Our findings raise awareness about energy consumption’s impact on software development. We also derive actionable implications for energy optimization at different levels (e.g., optimizing API usage or hardware accesses) during energy-aware software development.

## Table of Content

- [Prerequisites](#prerequisites)
- [Replicating Tables and Figures](#replicating-tables-and-figures)
- [Preprocessing](#preprocessing)
- [RQ1: Topics & Difficulty of Energy‑Related Questions](#rq1-topics--difficulty-of-energy‑related-questions)
- [RQ2: Intentions Behind Energy‑Efficient Questions](#rq2-intentions-behind-energy‑efficient-questions)
- [RQ3: What technologies are concerned in energy‑efficient development?](#rq3-what-technologies-are-concerned-in-energy‑efficient-development)

## Prerequisites
Our code is based on the following packages and versions:

* python: 3.11.11
* numpy: 1.26.4
* pandas: 2.2.3
* beautifulsoup4: 4.13.3
* sqlite: 3.45.3
* ntlk: 3.9.1
* openai: 1.64.0
* gensim: 4.3.3
* scipy: 1.13.1
* seaborn: 0.13.2
* spacy: 3.8.4
* tqdm: 4.67.1
* pyldavis: 3.4.1
* requests: 2.32.3
* matplotlib: 3.10.1
* sklearn: 1.6.1
* pydantic: 2.10.6

## Replicating Tables and Figures 
You can replicate Tables and Figures by runing the following Jupyter Notebooks:

Table 1: **cells 1–12 and 20–21** in ``LDA.ipynb`` (``LDA`` folder).
Table 2: ``rq1.ipynb`` in the ``analysis`` folder (**cells  1-26**) to compute topic frequency.
Table 3: **cells  1-20** in  ``rq1.ipynb`` to compute topic popularity.
Table 4: **cells 21-24** in ``rq1.ipynb`` to compute difficulty metrics per topic.
Table 5: **cells 1–7** in `rq2_intent.ipynb` (``analysis`` folder) 
Table 6: **cells 12-22** in ``rq2_intent.ipynb``
Table 7 and Table 8: **Cell 5**: Compute category distributions for each tag list

Figure 3: ``rq1.ipynb`` (**cell 26**) to plot topic trends over time.
  - Output: ``/analysis/topic_distribution.pdf``
  
Figure 4: **cells 11-12** in ``rq2_intent.ipynb`` to plot intent trends over time. 
  - Output: `/analysis/intent_distribution.pdf`
  
Figure 5: **cells 6–15** in `rq3_tag.ipynb` (``analysis`` folder) to plot the tag category distribution every 2 years.
  - Output: `/analysis/rq3.pdf`
  
Figure 6: **cells 16–23** in `rq3_tag.ipynb` to plot the device category distribution every 2 years.
  - Output: `/analysis/rq3_2.pdf`
  
## Preprocessing

### S3.1 Subject Dataset

#### Dataset  
This dataset (`stackoverflow.com.7z`) is not included due to its **large size**, but you can download it from [StackOverflow datadump](https://archive.org/details/stackexchange_2024123).  
`stackoverflow.com.7z` contains XML files with user information, post details, comments, etc.

#### Convert XML to SQL  
1. To process the raw data dump (extracted from ``stackoverflow.com.7z``), unzip the archive to obtain the .xml files. 
2. Run:
    ```bash
    python data_process/parseXML.py
    ```
   to populate the SQLite database `so-dump.db`.

### S3.2 Identifying Energy‑Related SO Posts

Navigate to the `data_process` folder, which contains the following scripts (execute in order):

1. **`parseXML.py`**  
   This script streams each Stack Overflow XML dump into a local SQLite database, cleans post bodies, and logs progress.  
   - For each file in **ANATOMY**:  
     1. Opens `{file}.xml` and creates the corresponding SQLite table if it doesn’t exist.  
     2. Estimates total rows using `count_elements_grep` and wraps parsing in a `tqdm` progress bar.  
     3. Iterates over each `<row>` element:  
        - For “Posts” tables, removes `<code>` content, collapses whitespace, unescapes HTML.  
        - Extracts attribute values in schema order.  
        - Inserts the row into SQLite with a parameterized INSERT.  
        - Clears the element from memory to keep parsing low-memory.  
     4. Commits after finishing each file.

2. **`filter.ipynb`**  
   This notebook filters Stack Overflow posts for energy-related content, analyzes and exports relevant statistics and answers, measures labeling agreement, and prepares post content for further use.
   - **Database Connection and Data Loading (cell 2)**  
     - Connects to a SQLite database (so-dump.db), a SQLite database of Stack Overflow posts 
     - Loads data into pandas DataFrames for processing
   - **Filtering Energy-Related Posts (cell 4)**  
     - Executes a SQL query to select posts (questions) created after 2008 that mention any of 12 keywords in the post body or title. 
     - Prints the number of matched posts.  
   - **Exporting Filtered Results (cell 5)**  
     - Converts the filtered results into a pandas DataFrame. 
     - Saves the filtered results to Excel files ``matched_2629_full.xlsx`` and ``matched_2629.xlsx``. 
   - **Post and Answer Statistics (cell 7)**  
     - Prints total questions and answers in the dataset.  
     - Calculates the total number of answers for the filtered energy-related posts. 
   - **Retrieving Accepted Answers (cells 9-11)**  
     - For filtered posts with an accepted answer, retrieves the corresponding answer details from the database. 
     - Saves these answers to an Excel file ``matched_answer_org.xlsx``. 
   - **Inter-Rater Agreement (cell 13)**  
     - Manual labeling:  
        Please refer to Section 3.2 to conduct manual inspection on two datasets.
       - Append annotator 1’s labels to ``matched_2629.xlsx`` as column `l1`.  
       - Append annotator 2’s labels to ``matched_2629.xlsx`` as column `l2`.  
       - After this, calculate Cohen’s kappa score to measure agreement between two labellers (`l1` and `l2`) on the filtered posts.  
     - Use annotator  3’s labels as column  `l3` to resolve conflicts
   - **Counting Accepted Answers (cell 15)**  
     - Counts the number of filtered posts that have an accepted answer. 
   - **Retrieving Unprocessed Posts (cells 17-18)**  
     - Retrieves the original post content for filtered posts from the database.   
     - Saves these posts to an Excel file ``matched_answer_org.xlsx``. 

The `filter.ipynb` output files:
- `matched_2629_full.xlsx` – All fuzzy‑matched results (archive)  
- `matched_2629.xlsx` – Filtered results for analysis  
- `matched_answer_org.xlsx` – Raw HTML answer bodies for posts in ``matched_2629.xlsx``
- `matched_org.xlsx` – Raw HTML question bodies for posts in ``matched_2629.xlsx``

---

## RQ1: Topics & Difficulty of Energy‑Related Questions

Visit ``LDA.ipynb`` in the ``LDA`` folder. It contains steps:

### S3.3 Pre‑processing Posts  
Pre-process posts for topic modeling. See **cells  2-5** in``LDA.ipynb``:
1. Title and Body Composition
2. Tokenization, Stemming, and Lemmatization
3. Stop Words Removal
4. Bag of Words


### S4.1.2 Topic Assignment

#### 1. Topic Number Selection  
Visit ``LDA.py`` in the ``LDA`` folder. It:
- Determines and prints the optimal number of topics (1-100 topics with 100 times tuning)
- Saves results to ``idea_topic_num_list.pickle``.

Note that it needs to read ``processed_docs.pickle`` which is generated in ``LDA.ipynb`` **cell 5**. 

Then run **cells 14-17** in ``LDA.ipynb`` to plot coherence and stability curves, marking the ideal topic number.


#### 2. Final Model Training & Visualization  
Execute **cells 1-12 and cells 18-19** in  ``LDA.ipynb``:
- Trains a final LDA model with the chosen topic number (i.e., num_topics=8 in our case).
- Prints each topic’s words & memberships.
- Visualizes topics inline via pyLDAvis. (run cell 18 until minimal overlap)
- Saves the model as ``lda_model_8``.

#### 3. Post‑processing Topics (Table 1)  
Run **cells 1–12 and 20–21** in ``LDA.ipynb``:
- Filters each topic to only the words for which it’s the highest-membership topic. 
- Prints the cleaned, non-overlapping topic definitions.

Outputs:
1. `processed_docs.pickle` – Tokenized, stemmed, lemmatized word vectors  
2. `corpus.mm` – Corpus for fast LDA retrieval  
3. `LDA.png` / `LDA.pdf` – Topic-number visualization  
4. `lda_model_8` – Final LDA model with the optimal number of topic

### Topic Frequency (Table 2, cell 16)  
Run  ``rq1.ipynb`` in the ``analysis`` folder (**cells  1-26**) to compute topic frequency.

### Computing Popularity (Table 3, cell 19)  
Run **cells  1-20** in  ``rq1.ipynb`` to compute topic popularity.

### Topic Distribution Over Time (Figure 3)  
Visit ``rq1.ipynb`` (**cell 26**) to plot topic trends over time (Figure 3) ``topic_distribution.pdf``.

### Calculating Difficulty Metrics (Table 4, cells 23)  
Run **cells 21-24** in ``rq1.ipynb`` to compute difficulty metrics per topic.

---

## RQ2: Intentions Behind Energy‑Efficient Questions

### LLM Labelers  
The ``LLM_labeler`` folder contains scripts for intent labeling.  

1. In `LLM_labeler/`, run:
```bash
python deepseekR1.py
python gpt.py
python llama.py
python mistral.py
python mixtral.py
python qwen.py
```
  - Each uses an LLM via Ollama to infer question intent
  - Note: the script is running on Ollama. 
  - Outputs are saved under /LLM_labeler
  - Excel files ending with **_0s** (e.g., `/LLM_labeler/277_LLM_gpt_0s.xlsx`) are generated from the LLM using the zero-shot prompt, otherwise the one-shot prompt is used (e.g., `/LLM_labeler/277_LLM_gpt.xlsx`).

### LLM Results Verification  
Run **cells  1-10** in `rq2_intent.ipynb` (under the `analysis` folder) to validate LLM results:

- **Cells  1–7:**  
  - Collect LLM predictions  
  - Define and apply the majority‑vote process  
  - Count category percentages  

- **Cells  8–10:**  
  - Computes Cohen’s kappa between human labels vs. LLM majority vote. 

This step produces``intents.xlsx`` with the final question‑intent decision.

### Number of posts per intention category (Table 5, cell 7)
  Run **cells 1–7** in `rq2_intent.ipynb` to compute the statistics for Table 5.

### Figure of Intent Distribution Every 2 Years  
- Run  **cells 11-12** in ``rq2_intent.ipynb`` to plot intent trends over time.  
- Output: `intent_distribution.pdf` (Figure 4).

### Intents behind each topic (Table 6, cell 19)
  Run ``rq2_intent.ipynb`` (**cells 12-22**) to compute statistics for Table 6.

  **Note:** This step generates `lda_membership.xlsx` with membership (importance) to each topic.

---

## RQ3: What technologies are concerned in energy‑efficient development?

Read the filtered question set (`matched_2629.xlsx`) and open `rq3_tag.ipynb` (in the `analysis` folder). Follow these steps:

1. **S4.3.2 Merging Synonymous Tags**  
   - **Cell 4:**  
    ```python
     merge_similar_tag()
     ```
    to group similar tags

2. **S4.3.2 Selecting Frequently Occurring Tags**  
   - **Cells 1–4**: Perform Pareto analysis:  
     - Rank merged tags by frequency.  
     - Identify the top tags covering 80% of occurrences (80/20 rule).

3. **S4.3.2 Grouping Tags**  
   - **Cells 3 & 5**: Manually defined canonical tag categories.
     - Create a `taglabels` mapping of high‑level categories (OS, Programming Language, Device‑all, Device‑mobile, etc.) to lists of Stack Overflow tag keywords.

4. **S4.3.2 Counting Posts**  
   - **Cell 5**: Compute category distributions for each tag list (Table 7 and Table 8).

5. **Tag Category Trend (Figure 5)**  
   - Run **cells 6–15** to plot the tag category distribution every 2 years.
   - Output: `rq3.pdf`

6. **Device Detail Trend (Figure 6)**  
   - Run **cells 16–23** to plot the device category distribution every 2 years.
   - Output: `rq3_2.pdf`