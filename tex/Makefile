
COMPILER = pdflatex

compile:
	${COMPILER} upstream.tex

compile-changelog:
	${COMPILER} revision-changelog.tex

compile-ps:
	latex upstream.tex
	dvips upstream.dvi

compile-bib: clean
	${COMPILER} upstream.tex
	bibtex upstream
	${COMPILER} upstream.tex
	${COMPILER} upstream.tex

import-from-dropbox:
	cp ~/Dropbox/thesis-nocentini/Words\ avoiding\ patterns/Algebraic\ generating\ functions\ for\ Riordan\ patterns.tex donatella.tex 
	cp ~/Dropbox/thesis-nocentini/Words\ avoiding\ patterns/Algebraic\ generating\ functions\ for\ Riordan\ patterns.pdf donatella.pdf 

deploy-to-dropbox:
	cp upstream.tex ~/Dropbox/thesis-nocentini/Words\ avoiding\ patterns/Algebraic\ generating\ functions\ for\ Riordan\ patterns.tex 
	cp upstream.pdf ~/Dropbox/thesis-nocentini/Words\ avoiding\ patterns/Algebraic\ generating\ functions\ for\ Riordan\ patterns.pdf 

clean:
	rm -f upstream.aux upstream.bbl upstream.blg upstream.log upstream.out upstream.pdf
