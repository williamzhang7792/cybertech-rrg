SHELL := /bin/bash
OUT := Cyber_RRG_Filing_WilliamZhang

.PHONY: all xlsx docx pdf clean

all: xlsx docx pdf

xlsx:
	python3 main.py

docx:
	cd scripts && npm install --silent
	node scripts/md_to_docx.js docs/01_Underwriting_Guidelines.md $(OUT)/02_Filing_Draft/Underwriting_Guidelines_v1.docx
	node scripts/md_to_docx.js docs/03_Policy_Forms_and_Endorsements.md $(OUT)/02_Filing_Draft/Policy_Forms_v1.docx
	node scripts/build_cover_note_docx.js

pdf:
	pandoc docs/00_Cover_Note.md -o $(OUT)/Cover_Note.pdf --pdf-engine=pdflatex -V geometry:margin=1in -V fontsize=11pt
	pandoc docs/00_Reasoning.md -o $(OUT)/Reasoning.pdf --pdf-engine=pdflatex -V geometry:margin=1in -V fontsize=11pt
	pandoc docs/Glossary.md -o $(OUT)/Glossary.pdf --pdf-engine=pdflatex -V geometry:margin=1in -V fontsize=11pt

clean:
	rm -f $(OUT)/*.pdf $(OUT)/*.docx
	rm -f $(OUT)/02_Filing_Draft/*.docx $(OUT)/02_Filing_Draft/*.xlsx
	rm -f $(OUT)/03_GTM/*.xlsx
	rm -f plots/loss_distribution.png
