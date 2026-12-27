# `raw_speeches/`

[Back to the project README](../README.md)

## Purpose

This directory holds plain-text speech and interaction transcripts used as inputs to the domain knowledge base. [`../add_speeches.py`](../add_speeches.py) reads `.txt` files here and appends their contents to [`../knowledge_base/kalam_data.txt`](../knowledge_base/kalam_data.txt).

## Contents

There are 33 `.txt` transcript files in this checkout, covering addresses, lectures, and interactions:

```text
Address and Interaction With the School Students of Nilgris.txt
Address and Interaction With the Students of Bharatiya Vidya Bhavan's Muktangan Exploratory Science Centre.txt
Address At The 100th Birthday Celebrations Of His Holiness Sree Sree Sivakumara Swamiji Tumkur.txt
Address at the 6th Annual Convocation of the VTU.txt
Address at the 77th Annual Convocation of Osmania University, Hyderabad.txt
Address at the Golden Jubilee Celebrations of Engineering Export Promotion Council.txt
Address at the Inauguration of the National Convention on Human Values in Education Through Jeevan Vidya,.txt
Address at the Inauguration of the Quality Conclave.txt
Address at the Inauguration of the Tele-radiology Set Up of Kakarla Subba Rao Radiological and Imaging Educational Sciences Trust(Krest).txt
Address at the National Awards for Nurses.txt
Address At The National Conference On 'religion, Spirituality And Education In The Challenging Globalized World' Mysore.txt
Address at the National Youth Awards.txt
Address at the Presentation of Gandhi Peace Prize 2005.txt
Address at the Shiksha E-award Event.txt
Address at the Symposium on International Automotive Technology.txt
Address at the Technology Day Awards Function 2007, New Delhi.txt
Address at the Valedictory Session and Conferment of the Pravasi Bharatiya Saman Awards at Fifth Pravasi Bharatiya Divas.txt
Address At The Xxviii Annual Convocation Of Postgraduate Institute Of Medical Education &amp.txt
address during the presentation of awards tobharat scouts and guides.txt
Address to the Indian Army Contingent Proceeding to Sudan and Congo.txt
Address to the Members of India Islamic Cultural Centre..txt
address to the rashtrapati bhavan communiity.txt
Address to the Students and Faculty Members of Defence Service Staff College.txt
Interaction meet of Eu and Indian science icons with indians students at the india-eu ministerial science conference.txt
Interaction With Teachers Nagaland University.txt
Interaction With the Students of Sree Guru Sarvabhouma Sanskrit Vidyapeetam.txt
Lecture to the Students of Iit Karagpur at Karagpur, West Bengal(Lecture-i).txt
Lecture to the Students of Iit Karagpur at Karagpur, West Bengal(Lecture-ii).txt
speech at the mcc convocation.txt
speech on world peace.txt
Thanks giving address to the nation.txt
the Presentation of the Air India National Rank and Bolt Awards.txt
Visit To Prayas Jaipur.txt
```

Filenames retain their source spelling and casing. No transcript-specific parsing module is required beyond UTF-8 text files.

## Use and maintenance

Run `python add_speeches.py` from the repository root after creating or refreshing the combined corpus. Each transcript is wrapped with a generated source label and type marker. This operation appends: running it again adds duplicate copies. Rebuild the canonical text intentionally before a repeat append, then run `python ingest.py` to replace the ChromaDB collection with embeddings for the current text.

## Dependencies and considerations

The script uses Python's standard library. Maintain UTF-8 text and verify spelling/provenance of each transcript. Confirm redistribution rights before publishing source content; Git availability of a file is not proof of permission.
