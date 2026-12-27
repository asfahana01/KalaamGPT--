# `raw_data/`

[Back to the project README](../README.md)

## Purpose

This is the input location for PDF books processed by [`../convertPDF.py`](../convertPDF.py). The script extracts text and writes labeled content to [`../knowledge_base/kalam_data.txt`](../knowledge_base/kalam_data.txt).

## Contents

This checkout currently has the following PDF inputs:

- `a vision for the new mellenium.pdf`
- `Electromagnetic_spectrum_A_friend_of_humanity.pdf`
- `Family_and_Nation..pdf`
- `Ignited_Minds.pdf`
- `My_Journey_Transforming_Dreams_Into_Actions.pdf`
- `Transcendence.pdf`
- `Turning_Points_A_Journey_Through_Challenges..pdf`
- `wingsOfFireBook.pdf`
- `You are born to blossom.pdf`

The PDFs themselves are ignored by Git through the root `.gitignore`; a fresh clone may have no source PDFs. This README documents the expected input directory and does not include or redistribute the PDF contents.

## Use and maintenance

Place authorized `.pdf` files here, then run `python convertPDF.py` from the repository root. The script processes filenames ending in lowercase `.pdf`, overwrites the combined corpus, and prints a summary. Run [`../add_speeches.py`](../add_speeches.py) afterward if transcript text should be appended, then run [`../ingest.py`](../ingest.py) to rebuild the vector collection.

## Dependencies and considerations

PDF extraction uses `PyMuPDF4LLM`, installed via [`../requirements.txt`](../requirements.txt). Check source-material permissions and ensure the resulting combined text is correct before indexing. Do not store credentials or unrelated private documents here.
