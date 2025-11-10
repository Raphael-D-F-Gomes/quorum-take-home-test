## Answering the assessment questions

### 1. Discuss your solution’s time complexity. What tradeoffs did you make?

The project’s core functions can be divided into two parts: validation and data processing. The validation part is useful for catching errors that can affect the core function results, such as references without records, values with the wrong data type, and values outside the pre-established categories. However, validation adds computational cost, therefore this step is optional in the workflow, allowing the user to choose whether they want to obtain results without validation.

Since validation and data processing are linear processes, the overall time complexity of the core function workflows is  
O(L + R) for `get_legislator_vote_summary()` and O(B + V + L + R) for `get_bills_vote_summary()`, where L is the number of rows in the table `legislators.csv`, R in `vote_results.csv`, V in `votes.csv`, and B in `bills.csv`.

Space complexity mirrors the time profile: everything remains linear with respect to the number of rows processed, with no higher-order blowups.

### 2. How would you change your solution to account for future columns that might be requested, such as “Bill Voted On Date” or “Co-Sponsors”?

The code was designed to facilitate scalability in terms of adding new features or modifying table models. The columns “Bill Voted On Date” and “Co-Sponsors” could serve as additional information in the output bills table. To add them, the only modifications necessary would be: adding these columns in the `groupby` at line 57 in `get_insights.py` (considering the columns would be in the input table `bills.csv`), and including these columns in the data models in `data_models.py` to be validated. 

This modification considers that bills have only one co-sponsor; otherwise, co-sponsors should be in a separate table associating sponsors to bills (e.g., id [int], sponsor_id [int], type [primary, secondary]).

### 3. How would you change your solution if instead of receiving CSVs of data, you were given a list of legislators or bills that you should generate a CSV for?

If I am receiving just the list of legislators or bills, I assume I would still have the other tables. The simplest way to write this solution would be to create a pandas DataFrame from the list. For example, the list would be an input parameter in the core functions `get_legislator_vote_summary(legislators: List[int])` and `get_bills_vote_summary(bills: List[int])`, and the pandas DataFrame would be created like `d = pd.DataFrame({"id": legislators})` instead of using the reader. The rest of the code could be maintained. It is beneficial to use well-established libraries such as pandas to ensure reliable and performant results.

### 4. How long did you spend working on the assignment?

3 hours and 40 minutes.
